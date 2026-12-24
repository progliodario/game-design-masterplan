# Android in-process SimulationBridge plugin

This is a Godot Android plugin v2 (Kotlin + JNI), not a GDExtension. The Android plugin API exposes a typed singleton to GDScript; JNI hosts the verified CPython 3.13.18 shared runtime without a TCP loopback server on Android.

## Runtime layout

The Android runtime workflow stages its verified CPython artifact into the AAR:

- `jniLibs/arm64-v8a/libpython3.13.so` — shared CPython runtime.
- `assets/python-runtime/lib/python3.13/**` — standard library and `lib-dynload`.
- `assets/python-app/simulation_host.py` and `assets/python-app/lifesim/**` — the exact shared allowlisted dispatcher and simulation package.
- `liblifesim_android.so` — JNI adapter linked to CPython.

At first start, the plugin copies assets into app-private storage, configures isolated CPython search paths, creates `BridgeApplication(..., transport="in-process")`, and returns bounded JSON request/response values. The session token is generated inside the plugin and is never exposed to GDScript. The dispatcher allowlist remains the security boundary; no arbitrary Python execution method is exported.

## GDScript singleton API

- `Engine.has_singleton("LifeSimulationAndroidKernel")`
- `initializeRuntime()`
- `request(method: String, paramsJson: String)` — returns a JSON response string.
- `shutdownRuntime()`

The plugin is built as debug and release AARs by CI and is enabled in the Godot Android export project. The Android APK job downloads the matching same-commit AARs before export and checks the signed APK for the CPython/JNI libraries and runtime/kernel assets. The integrated APK build and runtime/device handshake remain separate gates.

## Build

The workflow downloads and verifies official CPython 3.13.18, cross-builds arm64 with NDK 27.3.13750724/API 21, stages its headers/assets, and builds this AAR with Gradle/AGP for Godot 4.8.0.stable. A successful AAR proves packaging/linking only, not interpreter initialization inside the exported game.

Kotlin lifecycle note: Godot's plugin activity is nullable during lifecycle transitions. Runtime initialization now returns false when no Activity is available, and asset extraction fails closed with a clear error rather than dereferencing a null Activity.

The runtime bundle marker now includes the exact CI source SHA (or a local bundle version) so app-private Python assets are refreshed when the bundled kernel/dispatcher changes; extraction also verifies the expected stdlib and dispatcher files before reusing a prior copy. The Android runtime workflow builds both debug and release AARs.

The asset cache marker is keyed by `BuildConfig.BUNDLE_VERSION`, populated from `LIFE_SIM_BUNDLE_VERSION`/the Git source SHA in CI. A new game/kernel build therefore refreshes the app-private extracted source/runtime instead of silently reusing stale files. Both debug and release AAR variants are built and checksummed.
