# LIFE SIMULATION WORLD — Godot production project

**Status / Stato:** production gameplay prototype with kernel-backed NPC schedule/routes, player humanoid, district/home visual passes, clock-driven day/night, local needs and a timed paid work shift. Previous Godot 4.8 gameplay/save-load/SimulationBridge smoke and Windows export were verified on earlier source commits; the latest gameplay batch (source `4657499f27b488c8d568b0102254e8465237aa70`) is awaiting exact-SHA Godot import/gameplay smoke. Do not treat pending CI as a passed build. Linux and Windows CI passed the GDScript TCP client clock, nearby, kernel SaveStore and idempotent-command round-trips. The Windows debug EXE bundles official CPython 3.14.11 embeddable runtime, reference package and sidecar; the exported game launches, handshakes and gracefully shuts down its own sidecar. Artifact ZIP: 47,991,110 bytes, ID `17766333255`. Manual GUI play and Android/device qualification remain open. This is not yet the release vertical slice.

## Toolchain

- Godot **4.8-stable**, standard build, GDScript (no .NET).
- Engine pin: engine-version.txt.
- No third-party plugins, paid services or external assets.
- Renderer: Godot Mobile renderer, chosen as a common initial Windows/Android baseline. Visual quality and target-device performance remain unmeasured.

Download the exact standard build from the official Godot 4.8 archive:
https://godotengine.org/download/archive/4.8-stable/

Open project.godot in the editor and press F6/F5 to run the current scene/project.

## Current gameplay bootstrap

The scene builds a small original district from primitive meshes at runtime: street, plaza, park, enterable home interior, simple furniture, park planting and clock-driven day/night lighting. It includes:

- a CharacterBody3D player with third-person spring-arm camera, collision, walking, sprint and jump;
- keyboard and mouse controls on desktop, basic on-screen movement/action buttons and right-side drag camera look on Android/iOS;
- a hinged, usable front door;
- Luca with kernel-backed schedule/route-node projection, active-journey movement, humanoid presentation and social interaction; offline presentation remains explicitly limited;
- shared contextual interaction system for the front door, sofa, kitchen counter, shower, bed, district job board and NPC; HUD prompts/feedback and pause/save/load menu;
- player-owned prototype needs (hunger, energy, hygiene, fun and social), a €50 starter wallet, meal/sleep/shower/relax activities, a 30-minute job shift paying €40, and offline fallback time progression;
- optional v1 host-save fields for player needs, wallet and active/completed work shifts; old v1 files without these fields retain safe defaults;
- a versioned local host save preserving player transform, door state, player needs, wallet and work-shift progress; legacy v1 files without the optional player fields load with defaults. NPC route/waypoint state is not stored in the host save.

The NPC routine is deliberately a small presentation-side placeholder, not the full authoritative simulation. The save file is also a first local prototype and does not yet use the Python SaveStore/SimulationBridge, migration, backup or platform durability guarantees. Player needs, wallet and work-shift progress are host-side prototype state, not yet authoritative kernel person/ledger state.

## Controls

| Action | Desktop | Touch |
|---|---|---|
| Move | W/A/S/D or arrow keys | Direction pad |
| Look | Mouse | Drag on right side of the screen |
| Sprint | Shift | — |
| Jump | Space | SALTA |
| Interact | E | USA |
| Pause | Esc | Ⅱ |
| Save / load | F5 / F9 or pause menu | Pause menu |

Approach the door or NPC and use E/USA when the interaction prompt appears. Move the player through the doorway to explore the simple interior.

## Local SimulationBridge sidecar prototype

`tools/simulation_sidecar.py` exposes the existing Python `SimulationBridge` and `SimulationPersistence` through a token-authenticated, loopback-only JSON-lines protocol. It binds only to `127.0.0.1`, caps request/response sizes and exposes a fixed allowlist of detached reads, whole-minute clock advancement, idempotent commands and SaveStore slot operations. Nine protocol transport regressions passed in targeted CI #60; a tenth standalone shutdown test remains to be run as part of the full kernel module. The GDScript StreamPeerTCP client passes end-to-end CI smoke against the Python sidecar on Linux and Windows (handshake, clock read/advance, nearby read, SaveStore round-trip and idempotent command receipt). Windows production build bundles CPython 3.14.11 and starts/stops the sidecar itself. Ongoing health monitoring/restart is not yet implemented.

## Windows development build

The project includes a committed `export_presets.cfg` with an unsigned Windows Desktop x86_64 debug preset. The GitHub Actions workflow downloads the official Godot 4.8 editor and export templates, installs only the Windows x86_64 templates, runs the gameplay acceptance smoke on Windows, exports `LIFE_SIMULATION_WORLD.exe`, starts it in headless mode, records its SHA-256 and uploads a 14-day ZIP artifact containing the game, embedded CPython runtime, reference package and sidecar. The exported executable's self-managed sidecar startup/handshake/shutdown is verified; this does not replace manual Windows UI testing or a signed public release.

## Headless checks

With the Godot 4.8 standard executable and the project root as the working directory, run:

    godot --headless --editor --path production/godot --quit-after 5
    godot --headless --path production/godot --script res://tests/headless_smoke.gd

The smoke checks scene construction, player/NPC humanoids, district lighting/vegetation, mobile controls, contextual home activities, needs decay, the 30-minute paid work shift, independent save-slot restoration and SimulationBridge round-trips. The current gameplay batch awaits exact-SHA CI. It does not replace manual Windows/Android interaction, packaging, sustained-performance or persistence qualification.

## Next production increments

1. Bind the NPC waypoint and gameplay loop to kernel-backed person/nearby/activity reads and validated SimulationBridge commands.
2. Replace the local JSON prototype save with kernel-owned SaveStore slots, autosave and recovery.
3. Add a reproducible Android debug export pipeline and emulator/device smoke where supported.
4. Perform manual Windows GUI playtesting when a desktop is available; tune movement, camera, collision, touch input and accessibility.
5. Expand the district with persistent needs/routines, work/social/economy loops, animation and audio.


## Android debug export

The `Android` export preset targets arm64 and the Godot 4.8 official templates. CI creates a short-lived debug keystore, exports and signs a debug APK, verifies its package identity/signature, and uploads a 14-day artifact. This is an offline gameplay prototype build only: the Python SimulationBridge host transport is not yet implemented on Android, and no physical-device installation/performance qualification is claimed. Workflow #33 verified the Android package ID/version, v2/v3 signature and arm64 native library on exact SHA `e3c4f27ba4d43c9d05837b371b4aa22f6a89562f`; artifact ID `17785653154` (54,786,561 bytes). The same run uploaded Windows artifact ID `17786547953` (47,997,690 bytes).

HUD: world clock and NPC activity/plan/nearby read models are persistent labels. Android debug build explicitly labels its offline status until an Android kernel-host transport exists.

Mobile controls: left-side movement pad; right-side drag to look; on-screen jump, sprint, interact and pause. Touch sprint uses the same input action as desktop Shift and is covered by headless input-routing smoke; physical device feel is not yet qualified.

Responsive mobile HUD scales touch controls against viewport size, wraps top status text, moves interaction prompts above the control cluster and releases held touch actions when the app loses focus to prevent stuck movement/sprint.

NPC presentation: Luca has billboarded 3D name and activity labels; activity text is populated from the kernel person/activity-plan read models and explicitly shows offline status when disconnected.

Transport implementation: `simulation_host.py` is the single-source dispatcher shared by the Windows loopback JSON-lines sidecar and Android embedded CPython. Desktop defaults to `loopback-jsonl`; Android will select `in-process` without duplicating domain or persistence logic.

The Windows sidecar is transport-only: it imports `BridgeApplication` and protocol constants from `simulation_host.py` rather than maintaining a second copy of the domain dispatcher. A regression test asserts both desktop and embedded-host entry points use the identical class.

The Godot headless acceptance smoke now verifies two independent local game slots end-to-end (player position/yaw, door state and NPC waypoint), restores each slot in both directions, rejects a path-traversal slot identifier, and cleans both files. The Windows SimulationBridge smoke separately verifies the same slot IDs in the authoritative kernel SaveStore.

Android integration now has a GDScript client path for the `LifeSimulationAndroidKernel` singleton. It validates protocol/contract/API revisions and uses the same kernel requests as desktop; the game remains explicitly offline if the AAR is not packaged or CPython initialization fails.

The production HUD now displays up to four sorted need values from Luca's authoritative `read_person.needs` projection, with a clear offline state when the kernel is unavailable. Headless gameplay acceptance checks the needs line after the kernel refresh.

Android APK export enables the Godot plugin v2 addon, waits for the CPython/JNI AAR built from the same commit, packages both debug/release plugin variants and asserts the signed APK contains `libpython3.13.so`, `liblifesim_android.so`, the Python standard library and shared SimulationBridge source. APK package presence is not yet a runtime handshake/device proof.

Same-commit packaging: the Android export job waits for the CPython runtime/plugin workflow matching the exact Git SHA, downloads both AAR variants, and validates the final signed APK contains both AArch64 native libraries and the Python runtime/kernel assets. The runtime handshake still requires emulator/physical-device testing.

Android export uses Godot's Gradle build path because Android v2 AAR plugins are only merged by `_get_android_libraries()` when `gradle_build/use_gradle_build` is enabled. CI installs the matching `android_source.zip` alongside debug/release APK templates and exports an APK with minimum SDK 24 to match the plugin AAR.

The CI-installed Android Gradle template keeps Jetifier enabled for legacy third-party libraries but adds `android.jetifier.ignorelist=LifeSimulationAndroidKernel` for this plugin's Kotlin AAR. The AAR uses Android platform and Godot APIs only, not legacy Support libraries; excluding it avoids a Jetifier parser failure on Kotlin metadata while preserving transforms for any other dependencies.


## Android test status and install gate

The Android native build, Godot plugin AAR build, signed integrated APK export and physical-device runtime are **four different evidence levels**. A successful AAR job does not mean an installable integrated game exists. The current integrated APK is still blocked until the same-commit Godot Gradle export passes.

Do not distribute or ask testers to install an older offline APK as the integrated build. Only use the artifact from a Godot workflow whose full source SHA matches the repository commit under test and whose Android job verifies the signed APK contains \`lib/arm64-v8a/libpython3.13.so\`, \`lib/arm64-v8a/liblifesim_android.so\`, \`assets/python-runtime/lib/python3.13/os.py\` and \`assets/python-app/simulation_host.py\`.

After packaging passes, follow [Android device test checklist](../../docs/ANDROID_DEVICE_TEST_CHECKLIST.md). Physical installation, CPython startup, plugin singleton, SimulationBridge handshake, SaveStore round-trip, touch and lifecycle must be explicitly tested; CI export alone cannot claim these results.

The Gradle template installer excludes only \`LifeSimulationAndroidKernel\` from Jetifier because this AAR uses Android platform/Godot APIs and has no legacy Support dependency. Keep Jetifier enabled for any other dependencies, use actual newline characters in \`gradle.properties\`, and run the installer regression tests before the Android export.


## Owner-observed Android session and visual production gap

A screenshot supplied by the owner on 2026-12-25 shows the Android game HUD displaying **"Kernel CPython Android collegato."** The current code emits this only after \`start_android_runtime()\` succeeds and the NPC status refresh completes. This is partial evidence of an Android in-app kernel startup/initial handshake in that session. The screenshot does not identify the APK source SHA/artifact, device model/OS, or prove save/load, touch feel, lifecycle, repeatability or sustained stability. Do not mark the complete Android device acceptance as passed.

The same screenshot identifies major visual debt: low-contrast HUD over a bright sky, a blue capsule placeholder player, a primitive blockout district, and horizontal fragmented bands across the scene/HUD. The cause of the bands is **unknown**; reproduce on-device, capture logcat/device/GPU metadata and compare Mobile vs Compatibility renderer before attributing it to the renderer or compositor.

The mobile HUD now groups the world clock, NPC state and needs inside a high-contrast translucent status panel, uses separate readable feedback/interaction cards, maps Android/iOS display safe-area insets into viewport coordinates, and reflows touch targets and prompts when the viewport changes. The headless smoke checks panel/button contrast and safe-area conversion; physical cutout/orientation usability still requires device acceptance.

Production visual priorities: (1) replace the capsule with an original animated humanoid (idle/walk/run/jump); (2) evolve the district blockout into a cohesive, detailed art-directed vertical slice; (3) reproduce the horizontal corruption on-device and diagnose with logcat/device/GPU metadata plus Mobile vs Compatibility renderer comparison. The bands remain unexplained; do not attribute their cause without device evidence. This is still a prototype, not a release-ready visual build.


### Player character increment

The placeholder capsule visual has been replaced by a lightweight procedural humanoid assembled from primitive meshes and original materials (skin, hair, shirt, trousers, shoes and a chest accent). An AnimationPlayer provides idle, walk, run and jump limb cycles selected from the existing CharacterBody3D movement, sprint and grounded state. The original capsule collision shape and third-person camera remain independent of the visual rig. Exact-SHA Godot headless import/gameplay smoke checks the humanoid hierarchy and all four animation clips; physical visual inspection remains open.


### District visual pass increment

The four distant blockout buildings now receive repeated framed/glazed windows, sills, entrances, plinths and roof cornices. The street includes a marked pedestrian crossing; the park gains raised planters, additional seating and lamps; the plaza has a simple vertical landmark and sign. These are visual-only meshes layered over the existing building/ground collision, deliberately avoiding a proliferation of physics bodies. Exact-SHA headless smoke checks facade and landmark presence; mobile rendering/performance still needs device acceptance.


### Playable home visual pass

The enterable home now has a roof/cornice, covered porch with posts, front windows with frames/mullions/shutters/sills, door number/light, and small garden planters. Interior props add sofa cushions, coffee-table legs, kitchen cabinetry/sink/backsplash and bed pillow/blanket. All added trim/furniture dressing is visual-only; the existing walkable layout, interactable furniture and collision boundaries remain unchanged. The Godot smoke checks representative exterior and interior pieces.
