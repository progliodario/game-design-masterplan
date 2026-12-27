# Engine Benchmark Execution Plan / Piano operativo dei benchmark del motore

**Status:** Procedure PROPOSED. Godot 4.8-stable Standard/GDScript is PROVISIONALLY SELECTED under DEC-047 for bootstrap only; all physical performance/platform gates remain UNMEASURED.  
**Parent specifications:** docs/07, docs/08, docs/13, docs/15 and docs/34.  
**Purpose:** ensure that competing engine candidates are compared against the same game workload, target devices and evidence standard.

## Production-first decision rule (DEC-046)

The benchmark plan is a qualification and comparison method, not a reason to postpone the production project indefinitely. Under the owner's standing delegation (DEC-038), the agent may select a **PROVISIONAL, reversible engine** using current official documentation, supported target platforms, toolchain maturity, licensing, implementation risk and zero-cost constraints. Physical Windows/Android measurements remain mandatory evidence for final performance qualification and may cause the engine choice to be revised, but they do not block project bootstrap or a compact gameplay prototype. Record every unmeasured hard gate as OPEN; never convert assumptions into benchmark results.

## 1. Decision boundary

The current candidates remain:
- Godot 4.8-stable Standard/GDScript — provisional production bootstrap engine under DEC-047;
- Unreal Engine 5.9 — retained comparative alternative;
- another candidate only when a documented requirement is unmet by both.

Select exact engine versions only when a benchmark is scheduled. At that time, record the exact editor/runtime version, export templates, SDK/NDK/toolchain versions, plugin versions, license terms and the official documentation checked on that date.

A score, marketing demonstration or successful desktop-only build is not sufficient to claim final platform qualification. An UNMEASURED physical gate keeps that qualification OPEN, but does not prevent a provisional, reversible engine decision under DEC-038 or starting the production project.

## 2. Fair-comparison rules

For every candidate:
1. Use the same authored district block, interior layout, NPC data, route, interaction script and persistence scenario wherever the engines permit.
2. Keep the workload, camera path, simulation seed, target resolution, quality intent and test duration constant.
3. Build from a clean checkout using documented commands; do not compare a debug build of one engine with an optimized build of another.
4. Record any engine-specific implementation difference rather than hiding it. If an equivalent workload is impossible, mark that comparison NOT EQUIVALENT and explain why.
5. Run repeated trials. Preserve raw captures and logs; report distributions, not only a best run or average FPS.
6. Do not compare results collected on different device classes as though the hardware were equivalent.

The benchmark scene is a technical measurement fixture, not final art direction. Use placeholder or licensed test assets with a recorded manifest. It must not consume unbudgeted paid services or assets.

## 3. Fixed workload

The compact benchmark district must include:
- one small outdoor street block with at least one region/cell boundary;
- one enterable interior with a meaningful room transition;
- one player character with movement, camera and interaction;
- a baseline population of 12 named persistent NPCs and 30 background agents, with a higher-load run at 60 background agents where feasible;
- schedules and simple autonomous activities for those NPCs;
- one simple job/task interaction and one commerce interaction;
- one weather/time change during the run;
- one persistent state change that is checked after save/load;
- a repeatable route that crosses outdoor space, an interior and a streaming boundary.

Keep the player path and NPC schedules deterministic. The chosen random seed and all time inputs must be recorded. NPCs must be persistent logical entities; do not count only rendered actors.

This workload derives from the vertical-slice content targets in docs/13. If it is reduced for a candidate, record the reduction and do not claim the reduced run proves the full target workload.

## 4. Device and build matrix

| Platform | Required test profile | Required evidence |
|---|---|---|
| Windows minimum | A physical or virtual test machine matching the generic minimum tier in docs/15; not the owner's private PC by default | Packaged build, driver/OS details, frame-time and memory captures, save/load result |
| Windows recommended | A machine matching docs/15 recommended tier | Same workload, full capture and repeatability |
| Windows high | Optional early profiling tier; required before a high-tier support claim | Same workload and scaling comparison |
| Android high reference | Xiaomi POCO F7 reference device | Store-like packaged build, sustained thermal run, frame-time, memory, temperature and power/battery observations |
| Android minimum candidate | A named mid-range device matching the candidate profile in docs/15 | Packaged build, app lifecycle, storage and sustained performance |
| Android recommended candidate | Named upper-midrange device when available | Same test and scaling profile |

A device profile is not considered tested merely because its nominal RAM or CPU class appears similar. Record exact model, SoC, RAM/storage variant, OS/build, graphics API, driver and display mode.

Do not infer compatibility for untested devices. The POCO F7 is a high-capability reference, not the Android minimum.

## 5. Test sequence

Run the following sequence for each candidate and target profile.

### A. Reproducible build gate
- Start from a clean checkout and documented toolchain.
- Build/package at least twice from the same commit and configuration.
- Record build success, duration, package size, warnings, failures and artifact hashes.
- Confirm that a second developer or clean CI worker can reproduce the build without undocumented manual steps.

### B. Functional smoke gate
- Launch, enter the district, move, use the camera and interact with a person and object.
- Enter and exit the interior.
- Trigger a schedule/activity and a simple world-state change.
- Save, terminate/relaunch the app and reload.
- Confirm stable entity identity, state continuity and no duplicate/lost transactions or entities.

### C. Streaming and traversal gate
- Repeat the fixed route across the region/cell boundary and interior transition.
- Record visible stalls, blocking loads, missing assets, collision gaps, pop-in and memory growth.
- Repeat enter/exit and boundary crossing to detect leaks or state duplication.

### D. Simulation load gate
- Run the baseline population, then the higher-load population.
- Record active actor count separately from logical NPC count.
- Record simulation update cost, path/decision cost, missed schedule events and deferred work.
- Confirm that LOD/abstraction does not erase important state or create teleportation, duplicate inventory or missed commitments.

### E. Persistence gate
- Save and reload a world with changed NPC schedules, relationship state, commerce state and object state.
- Perform repeated save/load cycles.
- Test app/process termination during a save where the platform allows safe fault injection.
- Verify recovery behaviour and record storage footprint and duration.
- Never count a test as PASS if the state reloads visually but logical references or ledgers are inconsistent.

### F. Sustained Android gate
- Warm the device to a representative operating state.
- Run the same workload continuously for at least 30 minutes.
- Record temperature/thermal state, frame-time trends, clock throttling, memory, power/battery behaviour and any background/app lifecycle interruptions.
- Repeat after a cool-down. A short cold-start run cannot substitute for this gate.

The 30-minute duration is the minimum proposed benchmark protocol, not a claim that it proves all-day thermal or battery behaviour.

## 6. Measurements and raw evidence

For every run, capture:

| Category | Required fields |
|---|---|
| Identity | Engine/version, commit, build config, run ID, date/time, tester |
| Device | Exact model, OS/build, CPU/SoC, GPU, RAM, storage, driver/API, display/resolution |
| Rendering | Frame-time P50/P95/P99/P99.9, worst spike, dropped-frame count, resolution scale, CPU/GPU frame time |
| Memory | Process peak/steady RAM, GPU memory where available, load-time high-water mark, growth over repeated traversal |
| Streaming | Load/unload duration, visible hitches, blocking events, asset/collision errors |
| Simulation | Logical NPC count, active rendered count, update cost, missed events, path/decision cost, LOD transitions |
| Persistence | Save/load duration, file size, success/failure, recovered generation, checksum/reference validation |
| Android sustained | Temperature/thermal status over time, throttling, battery/power observations, frame-time trend |
| Build | Clean build success, package size, duration, warnings, artifact hash, required manual steps |
| Economics | Required paid plugins/services/assets, recurring costs, license or royalty obligations |

Store raw data as CSV/JSON where practical and retain trace/capture files with a short README. Report median and percentile values across repeated runs. Never replace a failed run with a best-case run without preserving and explaining the failure.

## 7. Result classification

Every gate receives one of four labels:
- **PASS:** executed on the named target with evidence and acceptance conditions met;
- **FAIL:** executed and did not meet an acceptance condition;
- **UNMEASURED:** no valid evidence exists;
- **NOT EQUIVALENT:** workload could not be matched, so the comparison cannot decide that dimension.

Do not convert UNMEASURED or NOT EQUIVALENT into PASS. Record the reason, owner and required next action.

Performance targets are inherited from docs/15 and remain planning targets until measured. Use the intended target tier for each run; do not silently lower resolution, simulation density or visual settings to make a candidate appear successful. Any reduced profile must be recorded as a separate profile.

## 8. Candidate scorecard

After all hard gates are measured, score each candidate from 1–5 for:
- platform/build reliability;
- representative frame-time and memory headroom;
- streaming and large-world tooling;
- character, animation and interaction workflow;
- data-driven simulation integration;
- persistence and migration support;
- profiling/debugging and reproducibility;
- Android deployment and sustained operation;
- accessibility/input workflow;
- license, total cost and zero-spend compatibility;
- time and complexity to deliver the same vertical-slice scope.

Add evidence references beside every score. Do not assign arbitrary weighted totals before the workload and target profiles are measurable; the delegated agent sets and documents weights under DEC-038 from the approved product priorities, including rationale and sensitivity analysis. Missing measurements remain UNMEASURED, never fabricated. Any mandatory gate FAIL or UNMEASURED blocks selection regardless of score.

## 9. Required benchmark report

Create a dated report under `benchmarks/<engine>/<YYYY-MM-DD>/` (or an equivalent folder agreed before testing). Start from [`benchmarks/REPORT_TEMPLATE.md`](../benchmarks/REPORT_TEMPLATE.md) and follow [`benchmarks/README.md`](../benchmarks/README.md) for directory, evidence and privacy rules. The report must contain:
1. executive result and recommendation;
2. exact software/device manifest;
3. commit/build/artifact hashes;
4. workload and seed;
5. commands and manual steps;
6. raw captures and percentile summaries;
7. functional, streaming, simulation and persistence results;
8. Android thermal-soak results;
9. licensing/cost check with official source and access date;
10. known limitations, failed runs and non-equivalent comparisons;
11. PASS/FAIL/UNMEASURED hard-gate table;
12. open risks and next actions.

Do not commit large packaged binaries or private device identifiers. Link to a permitted artifact store and keep enough metadata in Git for reproducibility.

## 10. Autonomous decision and evidence gate

The agent selects the engine under DEC-038; no additional owner approval is required. A final, evidence-backed selection should satisfy:
- both leading candidates have comparable evidence, or a documented technical reason explains why one cannot be tested;
- every mandatory hard gate is PASS for the selected candidate; any UNMEASURED item is explicit and its consequence is recorded;
- licensing, current platform support and any required paid services are rechecked; paid services remain disallowed under DEC-039;
- the report includes raw evidence and reproducible commands;
- the vertical-slice workload is measured on Windows and Android target profiles when the physical devices are available.

If physical evidence is unavailable, the agent may make a provisional technical selection based on reproducible non-device evidence and documented trade-offs, but must keep target qualification OPEN and must not claim measured performance or platform readiness. A benchmark does not authorize unsupported performance claims or external store/legal actions.


## Bootstrap state after DEC-047 / Stato del bootstrap dopo DEC-047

A real Godot 4.8 production project exists at production/godot/. The gameplay baseline is verified on SHA 0c392a0e78bcbdd23e2452947acbc1ed5952adb7: Godot #163 passed Linux headless gameplay/save/load/SimulationBridge smoke, Windows x86_64 packaged development export with CPython/sidecar lifecycle and Android arm64 debug APK export. CPython Android AAR/runtime #118 passed on the same SHA and was consumed by the APK job.

Later repository-only evidence: Fast #289 and CodeQL #722 passed on exact repository SHA fd636ba23972f860120c58436176ca7ae4b5a8b2. The complete reference matrix #676 (585 tests/10 jobs) and CodeQL #719 passed on predecessor SHA df99985db4d8ee2d5373ed409b05fb7885dd0e65. Do not treat these as benchmarks or acceptance for the current documentation HEAD.

The project is a functioning development prototype, not a completed benchmark fixture, vertical slice or release candidate. Physical Windows GUI and Android device/emulator acceptance, install/upgrade, frame-time, CPU/GPU, memory, streaming, sustained thermals, battery and physical storage qualification remain UNMEASURED. An Android horizontal-banding report remains undiagnosed until reproduced with the exact APK, device/GPU/OS and logs.
