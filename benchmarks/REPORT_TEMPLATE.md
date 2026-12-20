# Engine benchmark report

> Replace placeholders with measured evidence. Use UNMEASURED when no valid measurement exists. Never invent estimates or convert missing evidence into PASS.

## 1. Executive result

- Report ID: `<run-id>`
- Date/time UTC: `<ISO 8601>`
- Status: DRAFT / COMPLETE / BLOCKED
- Candidate and exact version: `<engine/version>`
- Recommendation: NONE / `<candidate>`
- Owner approval: NOT REQUESTED / PENDING / APPROVED / REJECTED
- Comparable run IDs: `<IDs>`

### Decision summary

`<Measured outcomes, failed gates, and trade-offs only. A recommendation is not approval.>`

## 2. Reproducibility manifest

| Field | Value |
|---|---|
| Source repository | `<URL>` |
| Full source commit | `<SHA>` |
| Workload version and seed | `<version / seed>` |
| Clean checkout | PASS / FAIL |
| Build/run repetitions | `<count>` |
| Artifact SHA-256 | `<hash>` |
| Raw evidence path | `<path or artifact URL>` |

## 3. Engine and toolchain

| Component | Exact version | Official source URL | Access date | Notes |
|---|---|---|---|---|
| Editor/runtime/export templates | | | | |
| Compiler/.NET/SDK | | | | |
| Android SDK/NDK/JDK | | | | |
| Plugins/packages | | | | |
| Graphics API | | | | |
| License/royalty terms | | | | |
| Paid services required | | | | |

## 4. Device and OS manifest

| Field | Windows minimum | Windows recommended | Android minimum | Android high reference |
|---|---|---|---|---|
| Exact sanitized model | | | | |
| CPU/SoC | | | | |
| GPU | | | | |
| RAM/storage tier | | | | |
| OS/build | | | | |
| Driver/graphics API | | | | |
| Resolution/refresh rate | | | | |
| Power mode/thermal state | | | | |

Do not identify a device by serial number, MAC address, or owner. A profile counts as tested only when its exact sanitized model and configuration are recorded.

## 5. Fixed workload

| Workload item | Required profile | Actual | Evidence/deviation |
|---|---|---|---|
| District outdoor block | 1 | | |
| Enterable interior | 1 | | |
| Persistent named NPCs | 12 | | |
| Background agents baseline | 30 | | |
| Background agents high load | 60 where feasible | | |
| Player movement/camera/interaction | Included | | |
| Job/task interaction | Included | | |
| Commerce interaction | Included | | |
| Weather/time transition | Included | | |
| Save/load state verification | Included | | |
| Region/cell boundary crossing | Included | | |
| Interior enter/exit | Included | | |
| Player route and duration | Fixed across candidates | | |
| Random seed/simulation start | Fixed across candidates | | |

A reduced workload is a separate profile and cannot establish the full vertical-slice gate.

## 6. Build and packaging

| Measure | Run 1 | Run 2 | Run 3 | Notes |
|---|---:|---:|---:|---|
| Clean build PASS/FAIL | | | | |
| Build duration | | | | seconds |
| Package size | | | | bytes |
| Warnings/errors | | | | IDs and counts |
| Undocumented manual steps | | | | |
| Artifact SHA-256 | | | | |
| Launch on target profile | | | | |

## 7. Rendering and frame time

Preserve raw samples in `raw/frame-times.csv`. Record capture duration, warm-up, sampling interval, and missing samples. Do not use average FPS alone.

| Metric | Run 1 | Run 2 | Run 3 | Target from docs/15 | Result |
|---|---:|---:|---:|---:|---|
| Frame time P50 (ms) | | | | | |
| Frame time P95 (ms) | | | | | |
| Frame time P99 (ms) | | | | | |
| Frame time P99.9 (ms) | | | | | |
| Worst frame spike (ms) | | | | | |
| Dropped frames | | | | | |
| CPU frame time P95 (ms) | | | | | |
| GPU frame time P95 (ms) | | | | | |
| Resolution scale | | | | | |

## 8. Memory and streaming

| Metric | Run 1 | Run 2 | Run 3 | Limit/target | Result |
|---|---:|---:|---:|---:|---|
| Peak process RAM | | | | | |
| Steady process RAM | | | | | |
| GPU memory peak | | | | | |
| Memory growth over repeated traversal | | | | | |
| Region load P95 (ms) | | | | | |
| Interior transition P95 (ms) | | | | | |
| Blocking load count | | | | 0 expected | |
| Missing asset/collision errors | | | | 0 expected | |
| Visible stalls/pop-in | | | | describe | |

## 9. Simulation and NPCs

| Metric | Baseline population | High-load population | Evidence |
|---|---:|---:|---|
| Logical persistent NPC count | | | |
| Active rendered NPC count | | | |
| Simulation update P95 (ms) | | | |
| Path/decision update P95 (ms) | | | |
| Missed schedule events | | | |
| Deferred simulation work | | | |
| LOD/abstraction transitions | | | |
| State continuity errors | | | |

Report logical NPC count separately from rendered actor count.

## 10. Persistence and recovery

| Scenario | Result | Duration | Evidence/notes |
|---|---|---:|---|
| Save changed NPC/relationship/commerce state | PASS/FAIL/UNMEASURED | | |
| Load and validate references/ledgers | PASS/FAIL/UNMEASURED | | |
| Repeated save/load cycles | PASS/FAIL/UNMEASURED | | |
| Process interruption during save | PASS/FAIL/UNMEASURED | | |
| Backup recovery | PASS/FAIL/UNMEASURED | | |
| Checksum/reference validation | PASS/FAIL/UNMEASURED | | |
| Slot selection/deletion | PASS/FAIL/UNMEASURED | | |
| Save footprint/free-space behaviour | | | |

A visually restored scene is not PASS if entity references, ownership, inventories, or financial ledgers differ.

## 11. Android sustained thermal run

- Sanitized exact device model: `<model>`
- Duration: `<at least 30 minutes>`
- Warm-up/cool-down procedure: `<procedure>`
- Raw thermal log: `raw/android-thermal.csv`
- Clock throttling: `<observed / not observed / unmeasured>`
- Battery/power method and result: `<method/result>`
- Lifecycle interruptions: `<details>`

| Time | Temperature/thermal state | CPU/GPU clocks | Frame-time P95 | RAM | Battery/power |
|---|---|---|---:|---:|---|
| Start | | | | | |
| 5 min | | | | | |
| 10 min | | | | | |
| 15 min | | | | | |
| 20 min | | | | | |
| 25 min | | | | | |
| 30 min | | | | | |

A cold-start benchmark does not replace sustained testing. Do not claim day-long thermal or battery behaviour from a 30-minute run.

## 12. Mandatory gates

Use only PASS, FAIL, UNMEASURED, or NOT EQUIVALENT. A mandatory FAIL or UNMEASURED blocks selection.

| Gate | Status | Evidence link | Next action/owner |
|---|---|---|---|
| Clean reproducible build | UNMEASURED | | |
| Packaged Windows minimum | UNMEASURED | | |
| Packaged Windows recommended | UNMEASURED | | |
| Packaged Android minimum | UNMEASURED | | |
| Functional vertical-slice smoke test | UNMEASURED | | |
| Streaming/traversal | UNMEASURED | | |
| Baseline simulation load | UNMEASURED | | |
| High simulation load | UNMEASURED | | |
| Save/load/recovery | UNMEASURED | | |
| Android sustained thermal | UNMEASURED | | |
| Licensing/cost/platform support | UNMEASURED | | |

NOT EQUIVALENT requires a documented reason and cannot be scored as a pass.

## 13. Candidate scorecard

Score 1–5 only after hard gates are measured and cite evidence. Do not calculate weighted totals until the owner approves the weights.

| Dimension | Score | Evidence | Risk/limitation |
|---|---:|---|---|
| Platform/build reliability | | | |
| Frame-time/memory headroom | | | |
| Streaming/large-world tooling | | | |
| Character/animation/interaction workflow | | | |
| Simulation integration | | | |
| Persistence/migration support | | | |
| Profiling/debugging | | | |
| Android deployment/sustained operation | | | |
| Accessibility/input workflow | | | |
| License/total cost/zero-spend compatibility | | | |
| Time to deliver equivalent vertical slice | | | |

## 14. Failed runs and deviations

List every failed or excluded run, cause, and disposition. Preserve raw evidence; do not silently remove inconvenient results.

## 15. Recommendation and approval

- Technical recommendation: NONE / `<candidate>`
- All mandatory gates PASS: YES / NO
- Comparable evidence available: YES / NO
- Licensing/platform support rechecked: YES / NO
- Owner approval: NOT REQUESTED / PENDING / APPROVED / REJECTED
- Decision-log entry: `<ID or not recorded>`
- Approval date: `<date or not approved>`

A report or technical recommendation does not approve the final engine, scope, platform promise, or creative direction.
