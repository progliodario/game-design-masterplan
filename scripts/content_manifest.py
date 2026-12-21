"""Validate content provenance metadata using only the Python standard library."""

from __future__ import annotations

import json
import re
from pathlib import Path
from urllib.parse import urlsplit

FIELDS = frozenset(
    {
        "id",
        "name",
        "category",
        "source_type",
        "creator",
        "source_uri",
        "license_id",
        "attribution",
        "status",
        "platforms",
        "dependencies",
        "version",
    }
)
ID = re.compile(r"^[a-z0-9]+(?:[._-][a-z0-9]+)*$")
SOURCE_TYPES = frozenset({"original", "third_party", "procedural"})
STATUSES = frozenset({"draft", "review", "approved", "blocked"})
PLATFORMS = frozenset({"windows", "android"})
UNVERIFIED_LICENSES = frozenset({"unknown", "unverified", "tbd", "none"})


def _is_absolute_http_url(value: str) -> bool:
    """Return whether value is a syntactically valid absolute HTTP(S) URL."""
    if any(character.isspace() for character in value):
        return False

    try:
        parsed = urlsplit(value)
        # Accessing hostname and port performs validation that urlsplit itself
        # deliberately leaves lazy (for example malformed IPv6 and ports).
        hostname = parsed.hostname
        _ = parsed.port
    except ValueError:
        return False

    return (
        parsed.scheme in {"http", "https"}
        and bool(parsed.netloc)
        and bool(hostname)
        and not parsed.netloc.endswith(":")
    )


def validate_manifest(data: object) -> list[str]:
    """Return all detected manifest errors without raising on malformed input."""
    errors: list[str] = []
    if not isinstance(data, dict) or set(data) != {"schema_version", "assets"}:
        return ["manifest must contain only schema_version and assets"]

    if type(data["schema_version"]) is not int or data["schema_version"] != 1:
        errors.append("schema_version must be integer 1")

    assets = data["assets"]
    if not isinstance(assets, list):
        return errors + ["assets must be an array"]

    seen_ids: dict[str, int] = {}
    valid_ids: set[str] = set()

    for index, item in enumerate(assets):
        prefix = f"assets[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix} must be an object")
            continue

        missing = FIELDS - set(item)
        unknown = set(item) - FIELDS
        if missing:
            errors.append(f"{prefix} missing fields: {sorted(missing)}")
        if unknown:
            errors.append(f"{prefix} unknown fields: {sorted(unknown)}")

        identifier = item.get("id")
        if not isinstance(identifier, str):
            errors.append(f"{prefix}.id must be a lowercase stable identifier")
        else:
            folded = identifier.casefold()
            if folded in seen_ids:
                errors.append(
                    f"{prefix}.id duplicates assets[{seen_ids[folded]}] (case-insensitive)"
                )
            else:
                seen_ids[folded] = index

            if not ID.fullmatch(identifier):
                errors.append(f"{prefix}.id must be a lowercase stable identifier")
            else:
                valid_ids.add(identifier)

        for field in ("name", "category", "creator", "license_id", "version"):
            value = item.get(field)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{prefix}.{field} must be a non-empty string")

        source_type = item.get("source_type")
        if not isinstance(source_type, str) or source_type not in SOURCE_TYPES:
            errors.append(f"{prefix}.source_type is invalid")

        status = item.get("status")
        if not isinstance(status, str) or status not in STATUSES:
            errors.append(f"{prefix}.status is invalid")

        source_uri = item.get("source_uri")
        if not isinstance(source_uri, str):
            errors.append(f"{prefix}.source_uri must be a string")
        elif source_type == "third_party":
            if not _is_absolute_http_url(source_uri):
                errors.append(
                    f"{prefix}.source_uri must be an absolute HTTP(S) URL"
                )
        elif source_uri and not _is_absolute_http_url(source_uri):
            errors.append(
                f"{prefix}.source_uri must be an absolute HTTP(S) URL or empty"
            )

        license_id = item.get("license_id")
        if (
            source_type == "third_party"
            and isinstance(license_id, str)
            and license_id.strip().casefold() in UNVERIFIED_LICENSES
        ):
            errors.append(
                f"{prefix}.license_id must identify a verified third-party license"
            )

        attribution = item.get("attribution")
        if not isinstance(attribution, str):
            errors.append(f"{prefix}.attribution must be a string")

        platforms = item.get("platforms")
        if (
            not isinstance(platforms, list)
            or not platforms
            or any(not isinstance(value, str) or value not in PLATFORMS for value in platforms)
            or len(platforms) != len(set(platforms))
        ):
            errors.append(
                f"{prefix}.platforms must contain unique windows/android values"
            )

        dependencies = item.get("dependencies")
        if not isinstance(dependencies, list) or any(
            not isinstance(value, str) for value in dependencies
        ):
            errors.append(f"{prefix}.dependencies must be an array of IDs")
        else:
            if len(dependencies) != len(set(dependencies)):
                errors.append(f"{prefix}.dependencies must not contain duplicates")
            if isinstance(identifier, str) and identifier in dependencies:
                errors.append(f"{prefix}.dependencies must not include the asset itself")

    for index, item in enumerate(assets):
        if not isinstance(item, dict):
            continue
        dependencies = item.get("dependencies")
        if not isinstance(dependencies, list):
            continue
        for dependency in dependencies:
            if isinstance(dependency, str) and dependency not in valid_ids:
                errors.append(
                    f"assets[{index}].dependencies references unknown asset {dependency!r}"
                )

    return errors


def main() -> int:
    """Validate the checked-in manifest when this module is run as a script."""
    root = Path(__file__).resolve().parents[1]
    try:
        data = json.loads((root / "content/manifest.json").read_text(encoding="utf-8"))
        schema = json.loads(
            (root / "content/manifest.schema.json").read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Content manifest error: {exc}")
        return 1

    properties = schema.get("properties") if isinstance(schema, dict) else None
    version_schema = properties.get("schema_version") if isinstance(properties, dict) else None
    if not isinstance(version_schema, dict) or version_schema.get("const") != 1:
        print("Content manifest error: unsupported schema contract")
        return 1

    errors = validate_manifest(data)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1

    print(
        f"Content manifest OK: {len(data['assets'])} assets; "
        "provenance, license, platform and dependency fields valid."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
