#!/usr/bin/env bash
set -euo pipefail

source_root="${1:?Usage: build-cpython.sh /path/to/Python-3.13.18}"
cd "$source_root"

# CPython's Android cross-build first needs a native build Python.
python3 Android/android.py configure-build
python3 Android/android.py make-build
python3 Android/android.py pythoninfo-build

# Then configure and compile the Android host interpreter.
python3 Android/android.py configure-host aarch64-linux-android
python3 Android/android.py make-host aarch64-linux-android
