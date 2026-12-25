# Android device test checklist — LIFE SIMULATION WORLD

## Purpose and evidence levels

Use this checklist only after a same-commit Godot Android workflow has produced a signed integrated APK. Do not install an older offline APK and describe it as the embedded-kernel build.

Keep these gates separate:

1. Native CPython Android runtime build.
2. Godot Android plugin v2 debug/release AAR build.
3. Signed APK export with the AAR merged and required files present.
4. Actual emulator/physical-device execution and gameplay acceptance.

CI success at gate 3 does not prove gate 4.

## Obtain the correct APK

1. Open [GitHub Actions — Godot production game smoke](https://github.com/progliodario/game-design-masterplan/actions/workflows/godot-game-smoke.yml).
2. Open the latest successful run on \`main\`.
3. Confirm the run's full commit SHA equals the repository HEAD intended for testing.
4. Confirm the Android arm64 debug APK job is green.
5. Download the artifact named \`LIFE-SIMULATION-WORLD-Android-arm64-debug\`.
6. Extract the ZIP and locate the signed \`LIFE_SIMULATION_WORLD-Android-arm64-debug.apk\`.
7. Confirm its \`BUILD-INFO.txt\` records the same source commit. Never use an artifact from a different SHA.

The APK should be signed with an ephemeral CI debug key. It is for testing only, not store publication.

## Install

- Device: Android 8.0/API 26 or newer is the intended test baseline (plugin AAR minimum SDK is 24; use API 26+ for the owner's first test).
- Ensure at least 1 GB of free storage before installing; APK and extracted Python runtime require additional app-private space.
- Transfer the APK to the phone, open it from Files/Downloads, and permit installation from that source if Android asks.
- Alternatively use Android Platform Tools: \`adb install -r LIFE_SIMULATION_WORLD-Android-arm64-debug.apk\`.
- Launch LIFE SIMULATION WORLD and capture the first-start result. Do not clear app data between initial startup and SaveStore checks.

## First-run and kernel acceptance

Record each item as PASS, FAIL or NOT TESTED; attach logs for failures.

- [ ] App installs and launches without an Android package/signature error.
- [ ] Godot main scene loads; no immediate crash or black screen.
- [ ] \`LifeSimulationAndroidKernel\` singleton is registered.
- [ ] CPython 3.13.18 initializes from app-private runtime assets.
- [ ] SimulationBridge protocol/contract/API handshake succeeds; HUD does not show offline mode.
- [ ] Authoritative world clock read succeeds and advances while unpaused.
- [ ] NPC/person/activity/needs read models populate.
- [ ] NPC social interaction (greet or small talk) returns an accepted idempotent receipt and refreshes the read model.
- [ ] SaveStore save/list/load round-trip succeeds across two different slots.
- [ ] Movement pad, camera drag, jump, sprint, interact and pause work on touch.
- [ ] App pause/resume does not leave movement/sprint stuck and does not lose saved data.
- [ ] Force-stop/relaunch preserves saved state and reinitializes the embedded kernel safely.
- [ ] No native crash, ANR, repeated initialization, or unbounded memory growth during a 10-minute exploratory session.

## Evidence to record

- APK source SHA, GitHub workflow/run URL, artifact ID and APK SHA-256.
- Device model and Android version (only if voluntarily supplied by the tester).
- Result per checklist item, including NOT TESTED where no evidence exists.
- Relevant \`adb logcat\` excerpt for startup/handshake/native failures; redact personal identifiers.
- Test duration and reproducible steps for any failure.

## Commands for diagnostics

\`\`\`bash
adb install -r LIFE_SIMULATION_WORLD-Android-arm64-debug.apk
adb logcat -c
adb shell monkey -p com.proglio.lifesimulationworld 1
adb logcat -d | grep -iE 'LifeSimulationAndroidKernel|Python|SimulationBridge|FATAL EXCEPTION|AndroidRuntime'
adb shell dumpsys package com.proglio.lifesimulationworld
\`\`\`

On Windows PowerShell, replace \`grep\` with \`Select-String\`.

## Current known limitation

This checklist describes the required acceptance target, not a claim that the current build has passed it. The physical-device run remains OPEN until a tester actually installs the verified integrated APK and records results.
