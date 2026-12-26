# Android embedded CPython runtime

This directory contains the reproducible build contract for the Android kernel-host spike (DEC-048).

The GitHub Actions workflow `.github/workflows/android-python-runtime.yml` calls `build-cpython.sh`, which runs the documented four-stage sequence: configure/make the host build Python, then configure/make the Android arm64 Python. The single `build HOST` invocation does not create the prerequisite host build Python in the current CPython 3.13 Android driver.

The workflow:

1. Downloads the official CPython 3.13.18 source archive and verifies its published SHA-256.
2. Uses CPython's own `Android/android.py` driver to cross-build `aarch64-linux-android` with NDK 27.3.13750724 and Android API 21.
3. Requires the shared `libpython3.13.so`, headers, standard library and the `fcntl`, `_hashlib`, `_ssl` and `zlib` extension modules needed by the kernel/SaveStore.
4. Stages JNI shared libraries, Python assets and headers in the layout intended for the Godot Android plugin v2 AAR.
5. Emits a runtime manifest and SHA-256 inventory, then uploads a short-lived CI artifact.

**Scope:** this is a native CPython build/package-layout spike only. It does not yet build the GDExtension, Gradle AAR, start an interpreter inside Godot, or make Android gameplay kernel-connected. The current Android APK remains an explicitly offline prototype until those runtime and device acceptance gates pass.

Official references:
- CPython 3.13 Android build guide: https://github.com/python/cpython/blob/3.13/Android/README.md
- Python Android embedding guide: https://docs.python.org/3.13/using/android.html
- Godot 4.8 Android plugin v2 / GDExtension: https://docs.godotengine.org/en/4.8/tutorials/platform/android/android_plugin.html

Native build proof: CPython 3.13.18 for arm64/aarch64-linux-android was successfully built and packaged in workflow #3 (artifact `17794011132`). The downloaded artifact was independently inspected for ELF64/AArch64 `libpython3.13.so`, Python headers, stdlib, required `fcntl`/`_hashlib`/`_ssl`/`zlib` modules, Android dependencies and checksums. This still does not prove interpreter initialization inside Godot.

The Windows packaged-sidecar staging workflow now includes `simulation_host.py` alongside the transport entry point and `lifesim` package, matching the shared dispatcher import layout.
