#!/usr/bin/env python3
"""Install the official Godot 4.8 Android export templates from a TPZ archive."""
from __future__ import annotations

import argparse
import shutil
import sys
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
