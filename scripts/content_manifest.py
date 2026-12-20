"""Validate content provenance metadata using only the Python standard library."""
from __future__ import annotations
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
FIELDS = {"id","name","category","source_type","creator","source_uri","license_id","attribution","status","platforms","dependencies","version"}
ID = re.compile(r"^[a-z0-9]+(?:[._-][a-z0-9]+)*$")


def validate_manifest(data: object) -> list[str]:
    errors=[]
    if not isinstance(data,dict) or set(data)!={"schema_version","assets"}:
        return ["manifest must contain only schema_version and assets"]
    if type(data["schema_version"]) is not int or data["schema_version"]!=1:
        errors.append("schema_version must be integer 1")
    if not isinstance(data["assets"],list):
        return errors+["assets must be an array"]
    seen={}
    ids=set()
    for i,item in enumerate(data["assets"]):
        p=f"assets[{i}]"
        if not isinstance(item,dict):
            errors.append(f"{p} must be an object"); continue
        if FIELDS-set(item): errors.append(f"{p} missing fields: {sorted(FIELDS-set(item))}")
        if set(item)-FIELDS: errors.append(f"{p} unknown fields: {sorted(set(item)-FIELDS)}")
        ident=item.get("id")
        if not isinstance(ident,str):
            errors.append(f"{p}.id must be a lowercase stable identifier")
        else:
            folded=ident.casefold()
            if folded in seen:
                errors.append(f"{p}.id duplicates assets[{seen[folded]}] (case-insensitive)")
            else:
                seen[folded]=i
            if not ID.fullmatch(ident):
                errors.append(f"{p}.id must be a lowercase stable identifier")
            else:
                ids.add(ident)
        for key in ("name","category","creator","license_id","version"):
            if not isinstance(item.get(key),str) or not item[key].strip():
                errors.append(f"{p}.{key} must be a non-empty string")
        kind=item.get("source_type")
        if not isinstance(kind,str) or kind not in {"original","third_party","procedural"}: errors.append(f"{p}.source_type is invalid")
        status=item.get("status")
        if not isinstance(status,str) or status not in {"draft","review","approved","blocked"}: errors.append(f"{p}.status is invalid")
        uri=item.get("source_uri")
        if not isinstance(uri,str):
            errors.append(f"{p}.source_uri must be a string")
        elif kind=="third_party":
            parsed=urlsplit(uri)
            if parsed.scheme not in {"http","https"} or not parsed.netloc:
                errors.append(f"{p}.source_uri must be an absolute HTTP(S) URL")
        elif uri:
            parsed=urlsplit(uri)
            if parsed.scheme not in {"http","https"} or not parsed.netloc:
                errors.append(f"{p}.source_uri must be an absolute HTTP(S) URL or empty")
        if kind=="third_party" and str(item.get("license_id","")).casefold() in {"unknown","unverified","tbd","none"}:
            errors.append(f"{p}.license_id must identify a verified third-party license")
        if not isinstance(item.get("attribution"),str): errors.append(f"{p}.attribution must be a string")
        platforms=item.get("platforms")
        if not isinstance(platforms,list) or not platforms or any(not isinstance(x,str) or x not in {"windows","android"} for x in platforms):
            errors.append(f"{p}.platforms must contain unique windows/android values")
        elif len(platforms)!=len(set(platforms)):
            errors.append(f"{p}.platforms must contain unique windows/android values")
        deps=item.get("dependencies")
        if not isinstance(deps,list) or any(not isinstance(x,str) for x in deps):
            errors.append(f"{p}.dependencies must be an array of IDs")
        elif len(deps)!=len(set(deps)):
            errors.append(f"{p}.dependencies must not contain duplicates")
        elif ident in deps:
            errors.append(f"{p}.dependencies must not include the asset itself")
    for i,item in enumerate(data["assets"]):
        if isinstance(item,dict) and isinstance(item.get("dependencies"),list):
            for dep in item["dependencies"]:
                if isinstance(dep,str) and dep not in ids: errors.append(f"assets[{i}].dependencies references unknown asset {dep!r}")
    return errors


def main() -> int:
    try:
        data=json.loads((ROOT/"content/manifest.json").read_text(encoding="utf-8"))
        schema=json.loads((ROOT/"content/manifest.schema.json").read_text(encoding="utf-8"))
    except (OSError,json.JSONDecodeError) as exc:
        print(f"Content manifest error: {exc}"); return 1
    if schema.get("properties",{}).get("schema_version",{}).get("const")!=1:
        print("Content manifest error: unsupported schema contract"); return 1
    errors=validate_manifest(data)
    if errors:
        for error in errors: print(f"ERROR: {error}")
        return 1
    print(f"Content manifest OK: {len(data['assets'])} assets; provenance, license, platform and dependency fields valid.")
    return 0


if __name__=="__main__":
    raise SystemExit(main())
