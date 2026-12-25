#!/usr/bin/env python3
"""Install the official Godot 4.8 Android export templates from a TPZ archive."""
from __future__ import annotations

import argparse
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Sequence

REQUIRED_TEMPLATES = ("android_debug.apk", "android_release.apk", "android_source.zip")


def _find_member(archive: zipfile.ZipFile, filename: str) -> str:
    matches = [
        name for name in archive.namelist()
        if name.replace("\\", "/").endswith("/" + filename)
        or name.replace("\\", "/") == filename
    ]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one {filename!r} in export templates archive; found {len(matches)}.")
    return matches[0]



def _ignore_jetifier_for_plugin(source_template_path: Path) -> None:
    """Keep the Kotlin AAR out of Jetifier; it contains no legacy Support APIs."""
    with zipfile.ZipFile(source_template_path, "r") as source:
        infos = source.infolist()
        properties_members = [info.filename for info in infos if info.filename == "gradle.properties"]
        if len(properties_members) != 1:
            raise ValueError(
                "Expected exactly one root gradle.properties in android_source.zip; "
                f"found {len(properties_members)}."
            )
        properties_name = properties_members[0]
        properties = source.read(properties_name).decode("utf-8")
        ignore_lines = [
            line for line in properties.splitlines()
            if line.strip().startswith("android.jetifier.ignorelist=")
        ]
        if len(ignore_lines) > 1:
            raise ValueError("Godot Android template has duplicate Jetifier ignore-list settings.")
        if ignore_lines:
            current = ignore_lines[0].split("=", 1)[1].strip()
            patterns = [item.strip() for item in current.split(",") if item.strip()]
            if "LifeSimulationAndroidKernel" not in patterns:
                patterns.append("LifeSimulationAndroidKernel")
            replacement_line = "android.jetifier.ignorelist=" + ",".join(patterns)
            properties = properties.replace(ignore_lines[0], replacement_line, 1)
        else:
            properties = properties.rstrip("\r\n") + "\nandroid.jetifier.ignorelist=LifeSimulationAndroidKernel\n"
        # Read all entries before replacing the source archive. Windows does not
        # permit renaming over a ZIP that is still open by the source ZipFile.
        entries = [
            (info, properties.encode("utf-8") if info.filename == properties_name else source.read(info.filename))
            for info in infos
        ]

    with tempfile.NamedTemporaryFile(
        prefix="android-source-", suffix=".zip", dir=source_template_path.parent, delete=False
    ) as temporary:
        temporary_path = Path(temporary.name)
    try:
        with zipfile.ZipFile(temporary_path, "w") as patched:
            for info, data in entries:
                patched.writestr(info, data)
        temporary_path.replace(source_template_path)
    finally:
        temporary_path.unlink(missing_ok=True)

    with zipfile.ZipFile(source_template_path, "r") as patched:
        final_properties = patched.read("gradle.properties").decode("utf-8")
    final_ignore_lines = [
        line for line in final_properties.splitlines()
        if line.strip().startswith("android.jetifier.ignorelist=")
    ]
    if len(final_ignore_lines) != 1:
        raise ValueError("Godot Android template must retain exactly one Jetifier ignore-list property.")
    final_patterns = [
        item.strip()
        for item in final_ignore_lines[0].split("=", 1)[1].split(",")
        if item.strip()
    ]
    if "LifeSimulationAndroidKernel" not in final_patterns:
        raise ValueError("Godot Android template did not retain the plugin Jetifier ignore rule.")

def install(archive_path: Path, destination: Path) -> None:
    if not archive_path.is_file():
        raise FileNotFoundError(f"Export template archive not found: {archive_path}")
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path) as archive:
        version_member = _find_member(archive, "version.txt")
        with archive.open(version_member) as source:
            version = source.read(256).decode("utf-8-sig").strip()
        if version != "4.8.stable":
            raise ValueError(f"Expected Godot export templates 4.8.stable, got {version!r}.")
        with archive.open(version_member) as source, (destination / "version.txt").open("wb") as target:
            shutil.copyfileobj(source, target)
        for filename in REQUIRED_TEMPLATES:
            print(f"Installing {filename} from {archive_path.name}")
            member = _find_member(archive, filename)
            output_path = destination / filename
            with archive.open(member) as source, output_path.open("wb") as target:
                shutil.copyfileobj(source, target)
            if output_path.stat().st_size == 0:
                raise ValueError(f"Android export template {filename} was extracted as an empty file.")
            if filename == "android_source.zip":
                with zipfile.ZipFile(output_path) as source_template:
                    required = {"gradlew", "build.gradle", "settings.gradle"}
                    names = {name.rsplit("/", 1)[-1] for name in source_template.namelist()}
                    missing = required - names
                    if missing:
                        raise ValueError(f"Godot Android Gradle source template is missing required files: {sorted(missing)}")
                _ignore_jetifier_for_plugin(output_path)
    missing = [name for name in REQUIRED_TEMPLATES if not (destination / name).is_file()]
    if missing:
        raise RuntimeError(f"Android export template installation incomplete: {missing}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--destination", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        install(args.archive, args.destination)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"Android template installation failed: {exc}", file=sys.stderr)
        return 1
    print(f"Installed Godot 4.8.stable Android templates to {args.destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
