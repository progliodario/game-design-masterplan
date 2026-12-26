# Reference Prototype Test Report / Rapporto test del prototipo

**Latest exact-SHA verified full-matrix baseline:** CI run [#655](https://github.com/progliodario/game-design-masterplan/actions/runs/51892861813) passed all 584 tests across 10 CPython 3.11–3.15 × Ubuntu/Windows jobs on `a92db9c70f742677e7f65f4366d34cc32effb8c3` (Ubuntu: 584 passed; Windows: 583 passed plus one intentional case-insensitive-filesystem skip). CodeQL [#659](https://github.com/progliodario/game-design-masterplan/actions/runs/51892861842) completed Python and GitHub Actions on the same exact SHA. Fast targeted validation [#226](https://github.com/progliodario/game-design-masterplan/actions/runs/51892861799) also passed on that SHA. Godot [#124](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372186) and Android CPython runtime [#79](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372175) passed Linux/Windows gameplay and Android arm64 APK export gates on gameplay SHA `d66855c8abe21b72da2b82104e72f5a11a5dd696`. The Godot smoke saves and restores an active WorkTask via public Godot save/load methods (30/60 minutes, unchanged balance). Physical Android device acceptance, cross-store crash recovery and full transform/appearance persistence remain open; Godot #124 verifies active-WorkTask save/load through public Godot methods. CodeQL completion does not mean zero alerts or completed triage.
**584 test cases** (519 kernel tests, 43 save-store tests and 22 scenario tests). The paired matrix #642 / CodeQL #602 verified exact SHA `25a7ee99b3c02c8f0332252ba21a69410cf21cc9` at 576 tests; eight player identity, presence, needs, shop-catalog and employment/WorkTask regressions have since been added and await a completed current full matrix.

**Latest targeted verification:** Fast targeted validation [#170](https://github.com/progliodario/game-design-masterplan/actions/runs/51778026209) passed on Ubuntu and Windows on exact SHA `5054d1b6fdd0adafaf3f5deb67f60e6f7445a993`. Fast #171 on `f928f375` did not reach the targeted tests because the snapshot preflight caught the stale source inventory; no regression failure was reported by that run.

**SaveStore qualification harness execution:** CI #641 exercised the harness on ephemeral CI temporary volumes using CPython 3.13. Ubuntu: 43 SaveStore tests passed. Windows: 42 passed and one intentional case-insensitive-filesystem skip. Both required process-crash regression cases were observed. These are CI runner filesystem results, not physical target-device, storage-controller or power-loss qualification.

**Scope:** engine-independent reference prototype only; not a packaged game.  
**Chronology note:** headings marked pending/awaiting verification preserve the state at their historical checkpoints. Later exact-SHA closeout entries supersede those pending states; use the verification header above for the latest recorded baseline.

**SaveStore qualification harness execution:** CI #635 exercised the harness on ephemeral CI temporary volumes using CPython 3.13. Ubuntu: 43 SaveStore tests passed. Windows: 42 passed and one intentional case-insensitive-filesystem skip. Both required process-crash regression cases were observed. These are CI runner filesystem results, not physical target-device, storage-controller or power-loss qualification.

**Scope:** engine-independent reference prototype only; not a packaged game.  
**Chronology note:** headings marked pending/awaiting verification preserve the state at their historical checkpoints. Later exact-SHA closeout entries supersede those pending states; use the verification header above for the latest recorded baseline.  

## 1. Current suite inventory and pre-change verification baseline

The current source suite contains **584 test cases** (519 kernel tests, 43 save-store tests and 22 scenario tests). The `register_presence` command adds two regressions for a known route node, no-op/retry idempotency, unknown locations and active journeys. Later player identity/needs, shop-catalog and employment/WorkTask bridge regressions bring the current count to 584; the exact paired full-matrix baseline remains #642 at 576 tests. The preceding exact-SHA verified baseline for the DEC-040/041 claim-identity milestone contained 502 test cases (438 kernel, 42 save-store and 22 scenario tests). The 25 command-port tests and 6 nearby-read tests exercise validated player/NPC actions, detached person/nearby read models, access-aware options, stable cursors, fingerprinted retries and command-receipt restoration. Eight persistence-port tests cover bridge slot round-trip, restored command idempotency, missing slots, detached listing, deletion, autosave rotation, backup recovery and save-after-load continuation. Four NPC activity-interruption tests cover causal cancellation, input validation, suppression of premature completion effects and need-driven replanning. Six explainable-planner tests cover read-only decision traces, deterministic priority/fallback behaviour, location/resource constraints, social-target tie-breaking and occupancy blockers. Three activity-plan bridge tests verify host plan fidelity, read-only behaviour, identity validation and nested DTO detachment. Four memory-read tests verify participant-event evidence, causal metadata, detached nested payloads, strict limits, rejection of dangling event references and gap-free backward pagination; two memory-communication tests verify co-located source transfer, detached payload provenance, command idempotency and rejection of remote/unowned/missing evidence; two direct-observation tests verify current-tick co-location, detached witness evidence, idempotency and rejection of remote/stale/participant cases. The 449-test source added two backward-pagination/cursor regressions beyond the 447-test verified baseline. At the 452-test checkpoint, three evidence-linked inference regressions were added: explicit hypothesis creation from owned evidence, idempotent retry/readback, and relay without upgrading a hypothesis to fact; those tests were subsequently included in later exact-SHA verification. The API revision 14 employment bridge adds two regressions covering actor ownership, full WorkTask lifecycle, ledger payroll exactly once, command receipt replay after snapshot restore, and detached active-task read models. The v1.13 source-root projection adds four regressions: convergent communication branches from one root collapse to one distinct source root; two genuinely different event roots remain distinct; contestation preserves separate hypothesis and counter-evidence root sets; and cyclic source lineage is rejected. Distinct roots are not treated as independent witnesses, and the count is not confidence or a corroboration score. All four regressions are included in the 481-test suite verified by CI #571 on exact SHA `8e32e066a2db79fccac7c52b89a537637883d7cb`. Communication provenance is not equated with belief or comprehension, and observation is not a full sensory model. The 427-test v1.3 persistence source is verified by run #254: https://github.com/progliodario/game-design-masterplan/actions/runs/50623301084 (CPython 3.11–3.15 × Ubuntu/Windows; all 10 jobs successful) on commit `d13e97308e9cf9a56a845865af43f7b26aa22e3d`; CodeQL run #63 completed both Python and GitHub Actions analysis on that SHA. The 431-test activity-interruption source is verified by CI run #257 and CodeQL run #66 on `3071ed64dddbf81244357ab118bdb38ab4c6758e`. The 437-test explainable-planner source is verified by CI run #259 and CodeQL run #68 on `0e4ad345b9a76aa3f5585ac33db41b7eb9e1c32e`. The 440-test host activity-plan read-model source is verified by CI run #261 and CodeQL run #70 on `0a0f555efb9cb9387e11bcf23632c4a133c36e8b`. The 442-test event-backed NPC memory read-model source is verified by CI run #267 (10/10 jobs) and CodeQL run #76 on `5412d4ab5e9e9d7f0ba88cbacfc92ad217758a5c`. The 444-test explicit memory-communication source was verified by CI run #271 (10/10 jobs) and CodeQL run #80. The 446-test direct-observation source and documentation checkpoint were verified by CI run #274 (10/10 jobs) and CodeQL run #83 on exact SHA `b6944af5482e6cec1be4a9e60cdaccf63fd3fa31`. The 447-test payload-hardening source is verified by CI run #275 and CodeQL run #84 on exact SHA `a1aeaa672cfc9464d9ef0a20b86826e740d36c15`. Run #216: https://github.com/progliodario/game-design-masterplan/actions/runs/50573780191 (CPython 3.11–3.15 × Ubuntu/Windows; all 10 jobs successful). Ubuntu: 378/378; Windows: 377 passed and one intentional filesystem-specific skip.

- Python standard library only; no third-party dependency.

Coverage includes:
- engine-neutral host bridge v1: strict whole-minute advancement and receipts, explicit contract version, authoritative clock reads, bounded event pagination/cursor validation and gap detection, detached event payloads and JSON snapshots, cursor continuity after snapshot restore, and serialized concurrent advancement;
- engine-neutral host bridge v1.1: compact detached person reads, five existing kernel gameplay commands, explicit JSON argument schemas, typed outcomes, SHA-256 request fingerprints, idempotent retries under concurrency and replay continuity after world snapshot restoration;\n- engine-neutral host persistence v1.3: detached snapshot save, fresh bridge restore, command-receipt continuity, slot listing/deletion, autosave rotation and delegated backup recovery through SaveStore;
- NPC activity interruption: causal reason and elapsed/remaining time, no premature completion effects, and replanning through the existing need planner;\n- explainable NPC activity planning: read-only ordered candidate DTOs, deterministic selected action and explicit blocker/unavailable reasons;\n- host-facing `SimulationBridge.read_activity_plan`: locked detached decision DTO with no world mutation;
- duplicate identity rejection;
- world time advancement and prevention of reverse time;
- daily schedule recurrence;
- hourly need updates and need bounds;
- directed/asymmetric relationships;
- transaction balance and insufficient-funds behaviour;
- home capacity, reassignment and occupancy consistency;
- qualification-gated hiring and wage payment;
- work-task lifecycle: offer, accept, prepare, start, progress, pause/resume, submit, complete, fail/cancel, exactly-once payroll and skill growth;
- rejection of unpaid task offers, progress overruns and premature submission;
- work-task snapshot round-trip and schema v2 to v3 migration;
- NPC scheduled departures, persistent travel progress, arrival and workplace task start; occupied NPCs (active personal activity, active journey or active vehicle) cannot start a second non-transit scheduled journey; conflict is recorded as a missed schedule with a reason;
- NPC schedule input validation at Person construction, World.add_person and snapshot restoration, including list/object structure, strict HH:MM formatting, required arrival destination, supported travel mode and work-task/arrival dependencies;
- missed departure windows, unreachable destinations and world-clock consistency;
- regional weather persistence, validation and mode-specific travel-time penalties for rain, snow, wind and low visibility;
- future weather transitions, exact simulated-time activation, timezone validation, duplicate rejection and forecast queue persistence;
- deterministic demo-district weather transition from clear conditions to rain;
- product/business catalogue validation, retail sales, atomic stock purchases, business-funded payroll, daily operating-cost settlement, insolvency and schema v6-to-v7 migration;
- SimulationBridge v1.14/API revision 13 read-only Market catalogue DTO (opening state, stock, price, weight and need relief), plus Godot-side idempotent groceries purchase/consumption integration; exact-SHA Godot acceptance remains pending;
- weekly opening-hour constraints including overnight schedules, owner capital investment/withdrawal, business-to-business supplier payments and insolvency recovery;
- service catalogues, prepaid customer bookings, worker qualification and employer checks, material consumption, timed completion, queued cancellation/refunds and mid-service snapshot restoration;
- FIFO service dispatch, bounded order queues, concurrent service capacity and one-active-order-per-worker constraints;
- inventory reorder thresholds, paid supplier orders, delayed deliveries, duplicate-order suppression, insufficient-capital handling and in-transit snapshot restoration;
- personal product inventory, consumption quantities, need relief, inventory persistence and product-effect validation;
- weight-based carrying capacity, purchase rejection when overloaded, person-to-person item transfers, atomic capacity checks and schema v11-to-v12 migration;
- persistent home storage containers, public/private/restricted permissions, owner grants/revocation, storage capacity and schema v12-to-v13 migration;
- residential leases, deposits, recurring monthly rent, business/person landlords, arrears, partial/full arrears payments, three-period default and schema v13-to-v14 migration;
- metered electricity/water-style utility accounts, monthly billing, arrears, three-period disconnection, partial/full repayment, reconnection and schema v14-to-v15 migration;
- appliance-driven utility consumption per simulated minute, deterministic fractional remainders, disconnected-meter behavior and schema v15-to-v16 migration;
- flexible household membership, shared balances, contributions, organizer-controlled withdrawals, shared utility billing, member changes and schema v16-to-v17 migration;
- atomic save slots, generation counters, backup-only slot discovery, explicit recoverable-from-backup listing states, POSIX directory fsync after atomic replacement (with a platform-aware fsync-call regression assertion), strict envelope metadata checks (integer format version/generation and parseable timezone-aware UTC timestamps), SHA-256 checksums, backup recovery, autosave rotation, path-safe and case-insensitive slot IDs, Windows reserved-device-name rejection, case-collision reporting (with the dual-file collision case tested on case-sensitive filesystems and explicitly skipped where the filesystem cannot represent it), failed atomic-replacement preservation, dual-corruption fail-closed handling and file-based transit-pass persistence;
- need-driven NPC eating, drinking, showering, sleeping, resting and household socializing, with start_activity enforcing a distinct target from the same household at the same non-null location; invalid missing/self/non-household/remote targets are rejected; work/travel interruption guards and active-activity snapshot restoration;
- in-person/phone/online social interactions, reciprocal trust thresholds, asymmetric relationship deltas, social/stress need effects and invalid-context rejection;
- age calculation, birthday life-stage transitions, adult-only partner/spouse links, parent age-gap checks, chosen/adoptive family links, relationship ending and schema v18-to-v19 migration;
- adult-only consent requests, recipient-controlled acceptance/decline, withdrawal, expiry, in-person co-location checks, one-time completion and schema v19-to-v20 migration;
- access denial, deterministic security/witness detection, trespass/unauthorized-entry incidents, fines, fine payment and schema v20-to-v21 migration;
- vehicle ownership, authorized drivers, household-shared vehicle access, route-based driving, fuel consumption, refueling transactions, weather-adjusted drive times and schema v21-to-v22 migration;
- temporary/permanent route closures, detour selection, scheduled reopening, manual reopening, closure persistence and schema v22-to-v23 migration;
- hour-of-day car-traffic profiles, rush-hour travel-time scaling, non-car mode isolation, weather/traffic factor composition, profile validation and schema v24-to-v25 migration;
- scheduled public transport lines, weekday calendars, headway/departure calculations at intermediate stops, bidirectional and one-way routes, wait/ride time, fares, operator payments, save/load and schema v25-to-v26 migration;
- multi-line time-dependent transit routing, same-vehicle continuation, transfer buffers, per-boarding fares, atomic insufficient-fare rejection and transfer-leg reconstruction;
- first/last-mile walking access and egress, access-route exclusion through the destination, total multimodal journey time and inaccessible-stop rejection;
- NPC departure-time public-transit commutes, fare collection, active journey progression, arrival completion, save/load during travel, insufficient-fare failure, unavailable-route handling and use of owner-/operator-valid fare passes without duplicate payments;
- NPC arrival-deadline transit planning, latest feasible departure selection, first-mile walking in deadline calculations, no-service-before-deadline failure and planner clock restoration;
- temporary/permanent public-transport line closures, automatic restoration, manual reopening, alternative-line selection, closure persistence and schema v26-to-v27 migration;
- time-limited, owner-bound, issuer-bound public-transport fare passes, mode restrictions, purchase transactions, boarding-time validity, expiration across transfers, deterministic overlap selection, same-operator enforcement, snapshot and file-based SaveStore load, schema v27-to-v28 migration and atomic rejection of unaffordable purchases;
- vehicle odometer accumulation, fractional wear across journeys, paid repairs, repair authorization, repair limits and schema v23-to-v24 migration;
- snapshot round-trip and schema/reference rejection;
- contextual public/private interactions and explicit permissions; route graph shortest-time pathfinding, mode restrictions and travel-time advancement;
- sample district population and cross-system scenario continuity.

## 2. Reproduction

From `prototype/reference_sim`:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Historical run #213 verified the earlier 378-test suite; the current exact-SHA evidence is run #240 as recorded above. Regenerate this report after every code or test change; the count is evidence for that commit, not a permanent guarantee.

## 3. What this does not verify

- Unreal Engine or Godot integration;
- 3D rendering, animation, audio or user interface;
- Windows or Android packaged builds;
- sustained frame rate, memory, thermal behaviour or battery use;
- production-grade crash-safe storage;
- complex NPC planning, pathfinding or realistic city simulation;
- legal, medical or economic realism.

## 4. Known prototype limitations

- The simulation world is in-memory between saves, but the prototype includes a local SaveStore with temporary-file writing, flush/fsync, atomic replacement, SHA-256 integrity checking, one previous-generation backup and rotating autosaves. These mechanics have unit tests; POSIX now fsyncs the containing directory after atomic replacement. Windows currently performs file fsync plus atomic replacement without a portable stdlib directory fsync. Neither path is yet production-qualified for physical power loss, low storage or engine integration. SaveStore now journals multi-file autosave rotation and restores the previous complete set after abrupt process termination; the subprocess recovery regression is included in the 481-test suite verified by CI #571 on exact SHA `8e32e066a2db79fccac7c52b89a537637883d7cb`; it demonstrates process-interruption recovery, not physical power-loss durability.
- Schedule entries are simple time-of-day triggers without route feasibility.
- Needs rates are provisional scaffolding values.
- Jobs not linked to a business still use synthetic employer accounts; business-linked payroll uses actual business balances.
- Interactable access uses a small fixed verb set.
- No concurrency, multiplayer or network persistence is implemented.

## 5. Next engineering gates

1. Integrate task lifecycle with location-aware schedules, commute feasibility and workplace presence.
2. Add object/building room relationships and occupancy.
3. Expand business service capacity, shift rosters, customer demand, supplier delivery and task quality outcomes.
4. Add event-driven NPC replanning and knowledge provenance.
5. Extend SaveStore validation with process-kill/interruption, low-storage, concurrent-writer and platform-specific durability tests; the existing suite already covers checksums, corruption, previous-generation recovery, slot rotation and path safety.
6. After an explicit engine benchmark gate, integrate the reference rules into the chosen 3D engine with a stable authoritative-state bridge; no engine has been finally selected.

## 6. Interpretation

The test result demonstrates that selected rules can be executed and checked in a small reference model. It does not mean the final game or vertical slice is implemented.


## Orphan-temp cleanup contract

Cleanup is performed only while the same exclusive directory lock used by save/load/list/delete/autosave is held. It recognizes the eight-character random token generated by `tempfile` for primary writes and the fixed backup-copy temp suffix. This avoids age heuristics: a cooperating active writer cannot have a temp file while another process owns the lock. The implementation skips symlinks and unrelated names. Advisory locks on network filesystems and external writers that ignore the lock remain unqualified.


## 7. Host persistence port v1.3

Eight regression tests cover `SimulationPersistence`: save/load round-trip and idempotent command replay after restore; missing-slot handling; detached slot metadata; primary/backup deletion; autosave rotation; backup recovery; type validation; and advancing/saving a loaded bridge as a new generation. All file-level integrity, migration, locking and recovery semantics remain delegated to the existing SaveStore suite.


## Bounded NPC memory pagination follow-up

The existing memory-pagination regression now also appends a new event after the newest page has been read. It verifies that the older-page cursor remains anchored to the original event sequence, the historical traversal contains no duplicate or omitted records, and a fresh latest-page query includes the appended event. The test count remains 449 because this extends an existing test method. The read implementation now buffers at most the requested page of detached DTOs; constructing the event-ID index and validating every memory reference remain proportional to the world log and personal history, respectively. No memory retention, confidence, save compatibility or NPC-belief semantics were changed.


## Content provenance validator

A separate standard-library test suite covers the versioned content manifest independently of the 449 reference-simulation tests. Eleven tests cover empty-catalogue handling, valid original and third-party records, case-insensitive duplicate IDs, unverified license placeholders, invalid third-party source URLs, unresolved/self dependencies, unknown fields, unsupported platforms and strict schema-version types. The repository-integrity gate also validates the checked-in manifest on every CI matrix job. The manifest is intentionally empty; no asset import or license approval is claimed.


## Evidence-linked NPC inference

The suite adds three regressions for explicit inference records: two-to-eight owned source events, rejection of duplicate/unknown/unowned evidence, detached source metadata, inference provenance, stable-command idempotency, and in-person relay that preserves the nested hypothesis status instead of promoting it to fact. The new host operation is `infer_memory`; it does not add a save-schema field. Automatic inference, confidence calibration, contradiction resolution and behavioural integration remain outside this increment.


## Explicit NPC counter-evidence and contestation

Four regressions cover counter-evidence attached only to an owned inference hypothesis, detached preservation of both evidence sides, rejection of duplicate/unknown/unowned/non-hypothesis inputs, malformed payload atomicity, read-model status/provenance, idempotent retries and communication relay preserving the unresolved contested status. The new bridge operation is `contest_memory`; no save-schema migration is introduced and no automatic truth adjudication or confidence calibration is implied.


## Bounded NPC rumour lineage

Three regressions verify that social retellings preserve a stable root event and ordered source-event lineage, stop at eight hops without a partial append, and reject malformed or duplicate lineage metadata. Retellings remain traceable communications rather than independent original evidence.


## Prior exact-SHA verification baseline — NPC contestation and rumour lineage

CI run [#302](https://github.com/progliodario/game-design-masterplan/actions/runs/50633138685) passed all 10 CPython 3.11–3.15 × Ubuntu/Windows jobs on `bb9ad5fb7a43cd7e6eef3f5ae90ac5fea36f8065`. The 459 reference tests passed on Ubuntu; Windows passed 458 with one intentional case-insensitive filesystem skip. The separate 11-test content-manifest suite and repository-integrity checks also passed. CodeQL run [#111](https://github.com/progliodario/game-design-masterplan/actions/runs/50633138645) subsequently completed successfully on the same SHA. The later baseline CI #304 and CodeQL #113 also passed on ef512eebc673e243f980c014b4d90157cb787d99, before the current retelling-variant increment.


## Sender-authored NPC retelling variants

Four additional regressions verify detached preservation of the original source payload, readback isolation, inherited and appended retelling history across a relay chain, and rejection of malformed, non-JSON, oversized or corrupted account data without partial event append. These tests do not establish automatic semantic drift or truth evaluation.


## Bounded multi-recipient NPC memory propagation

Two regressions extend the reference suite for the new `share_memory_many` operation. The fan-out test checks the full eight-recipient limit, per-recipient memory readback, copied sender-authored retelling history, idempotent retry and later convergence of two branches while preserving their shared root and distinct immediate lineage. The rejection test verifies that remote, duplicate, self, undersized and oversized recipient sets cannot produce a partial delivery. The current suite inventory is 465 tests (412 kernel/bridge, 31 SaveStore, 22 scenarios). CI #336 on `884a73a34c1d960f8156272940959aba603c3157` exposed a stale report count before the full suite ran; the count is corrected here and awaits exact-SHA CI verification.


## Iterative and memoized NPC evidence-graph traversal

One regression extends the reference suite with a 1,100-edge inference chain, beyond the normal Python recursion limit. The memory read model must resolve the two original roots in their original order without `RecursionError`. The implementation uses iterative depth-first traversal and a per-read memo table, preserving fail-closed cycle and malformed-reference handling. The test inventory is now 470 tests: 417 kernel/bridge, 31 SaveStore and 22 scenarios. No persistence or snapshot schema changes.


## Exact-SHA verification — iterative evidence graph traversal

CI [#405](https://github.com/progliodario/game-design-masterplan/actions/runs/50654360628) completed successfully on `5ba5442eda418e7ea92d08fd2ca0577e3e134173`: all 10 CPython 3.11–3.15 × Ubuntu/Windows jobs passed. The full suite ran 470 tests on Ubuntu; Windows passed 469 with one intentional case-insensitive filesystem skip. CodeQL [#214](https://github.com/progliodario/game-design-masterplan/actions/runs/50654360619) completed successfully for Python and GitHub Actions on the same exact SHA. Workflow completion does not assert that the CodeQL alerts view is empty or that findings have been triaged. No local tests were run in this session.


## Final exact-SHA verification — current inventory

CI [#406](https://github.com/progliodario/game-design-masterplan/actions/runs/50654560978) completed successfully on `c469b1d5eaa222c1c03f80384372c6a9f3780c2f`: all 10 CPython 3.11–3.15 × Ubuntu/Windows jobs passed. The full suite ran 470 tests on Ubuntu; Windows passed 469 with one intentional case-insensitive filesystem skip. CodeQL [#215](https://github.com/progliodario/game-design-masterplan/actions/runs/50654560921) completed successfully for Python and GitHub Actions on the same exact SHA. Workflow completion does not assert that the CodeQL alerts view is empty or that findings have been triaged.


## Windows SaveStore lock acquisition hardening

The Windows path now retries documented `EACCES` contention from `msvcrt.LK_NBLCK` at 50 ms intervals rather than using `LK_LOCK`, which gives up after ten one-second attempts. A deterministic regression verifies acquisition after twelve simulated conflicts and immediate propagation of an unrelated `EBADF`. The existing cross-process serialization regression remains in place. Save format, snapshot schema and POSIX locking are unchanged. Exact-SHA CI/CodeQL verification is pending for this change.


## Exact-SHA verification — Windows lock retry hardening

CI [#408](https://github.com/progliodario/game-design-masterplan/actions/runs/50655675365) completed successfully on `23470e4603e61f4c6437a0618e97eaf5a5b85d9a`: all 10 CPython 3.11–3.15 × Ubuntu/Windows jobs passed. The full suite ran 470 tests on Ubuntu; Windows passed 469 with one intentional case-insensitive filesystem skip. CodeQL [#217](https://github.com/progliodario/game-design-masterplan/actions/runs/50655675427) completed successfully for Python and GitHub Actions on the same exact SHA. The deterministic regression verifies twelve simulated Windows lock-contention responses before successful acquisition and immediate propagation of an unrelated invalid-descriptor error. Workflow completion does not assert that the CodeQL alerts view is empty or that findings have been triaged.


## Exact-SHA verification — SaveStore guarantee alignment

CI [#410](https://github.com/progliodario/game-design-masterplan/actions/runs/50656296878) completed successfully on `8210bac8055fe04fc451b67479410feaf90133c7`: all 10 CPython 3.11–3.15 × Ubuntu/Windows jobs passed. The full suite ran 470 tests on Ubuntu; Windows passed 469 with one intentional case-insensitive filesystem skip. CodeQL [#219](https://github.com/progliodario/game-design-masterplan/actions/runs/50656296904) completed successfully for Python and GitHub Actions on the same exact SHA. This documentation/test-comment increment corrects obsolete claims that SaveStore lacks cross-process locking and clarifies that advisory locking serializes cooperating operations but does not make multi-file autosave rotation transactional against process termination or I/O errors. No runtime code or test count changed. No local tests were run in this session.


## Journaled autosave rotation recovery — pending verification

SaveStore now snapshots all existing autosave primary/backup files into a dedicated staging directory, fsyncs the copies, and publishes a versioned journal before changing any slot. If a process terminates during rotation, the next locked public operation restores the previous complete file set. Recovery copies rather than consumes staged originals, so a second process termination during rollback is recoverable on the next attempt. One subprocess regression terminates after the first rotation rename and again during rollback, then checks that all three previous generations are restored. The source suite is now 471 tests (417 kernel/bridge, 32 SaveStore, 22 scenarios). CI #413 stopped at the stale generated snapshot gate before running the suite; updated snapshot/counts and a fresh exact-SHA run are required. No local tests were run.


## Exact-SHA verification — journaled autosave rotation recovery

CI [#415](https://github.com/progliodario/game-design-masterplan/actions/runs/50657092551) passed all 10 CPython 3.11–3.15 × Ubuntu/Windows jobs on exact SHA `cbd851c96a9d9bd48da701f85a2b830917cffdd6`. The full suite ran 471 tests: Ubuntu 471 passed; Windows 470 passed plus one intentional case-insensitive filesystem skip. The separate 11-test content-manifest suite, generated session snapshot check, repository integrity checks and deterministic sample-district smoke test also passed. CodeQL [#224](https://github.com/progliodario/game-design-masterplan/actions/runs/50657092516) completed both Python and GitHub Actions analysis on the same SHA. The new SaveStore regression deliberately terminates a writer after the first autosave rotation rename, then interrupts rollback itself, and verifies that the next locked operation restores all previous generations. CI also caught an initial Windows error caused by fsync on a read-only staged-copy handle; opening that handle in update mode resolved it. No local tests were run. This process-interruption evidence is not physical power-loss or Android-device qualification.


## Autosave journal fail-closed validation — pending verification

Added three negative SaveStore regressions: malformed journal JSON, missing staging directory, and missing staged recovery copy. The tests verify `SaveIntegrityError`, retention of the journal and preservation of the affected current slot bytes. The current source inventory is 474 tests (417 kernel/bridge, 35 SaveStore, 22 scenarios). The latest completed baseline remains CI #416 / CodeQL #225 on `699f372f55b54637bd042588b1991329644b2942` with 471 tests; this new inventory awaits exact-SHA verification. No local tests were run.


## Autosave low-storage fault injection — pending verification

Added two deterministic ENOSPC regressions. Failure while copying the staging snapshot occurs before journal publication: existing generations remain unchanged and the next locked operation removes the orphan stage. Failure while fsyncing a restored rollback copy leaves the journal and staged originals intact, preserves the current target bytes, and allows a later recovery attempt to finish. The source inventory is now 476 tests (417 kernel/bridge, 37 SaveStore, 22 scenarios). CI #418 and CodeQL #227 verified the prior 474-test baseline on exact SHA `d75e9b08a160bbb78006a056cfcad196245549e1`; this new inventory awaits exact-SHA verification. No local tests were run. Targeted ENOSPC injection is not exhaustive storage-exhaustion or power-loss qualification.


## Recovery preflight before mutation — pending verification

A complete journal preflight now validates all listed staged copies and all destination file types before changing any live autosave path. A new multi-entry negative regression proves that a missing later staged copy cannot leave an earlier target partially restored. Current inventory is 477 tests (417 kernel/bridge, 38 SaveStore, 22 scenarios). The latest completed baseline remains CI #419 / CodeQL #228 on `a11ff2e0383576ed9942f9246c699c006a591a3d` with 476 tests; the new test awaits exact-SHA verification. No local tests were run.


## Destination-type preflight — pending verification

Added a second multi-entry regression for a non-regular live destination. Even with valid staged copies, a directory at a later autosave target must be rejected during preflight before any earlier target is replaced. The test verifies the earlier file remains unchanged and journal/stage are retained. Current source inventory is 478 tests (417 kernel/bridge, 39 SaveStore, 22 scenarios). CI #421 and CodeQL #230 verified the previous 477-test baseline on exact SHA `5e30e44ad51b29bdc1534b5daa2473ed353f9ec7`; the new test awaits exact-SHA verification. No local tests were run.


## Journaled autosave recovery, orphan cleanup and checksum compatibility — verified

SaveStore now narrowly reclaims the hidden temporary file used while publishing `.autosave-rotation.json`, without deleting malformed or similarly named unrelated files. New autosave rotation journals use version 2 and record a SHA-256 digest for every staged original. Recovery validates the complete checksum map and hashes every staged file during its preflight pass before changing any live autosave destination; unreadable or modified staged files fail closed while preserving the journal, stage and current live data. Version-1 journals remain backward-compatible and have a positive recovery regression proving byte-for-byte restoration and successful journal/stage cleanup.

The regression set covers exact-pattern orphan cleanup, corrupted version-2 staged-copy rejection before live mutation, and successful version-1 recovery. The source inventory is 481 tests (417 kernel/bridge, 42 SaveStore, 22 scenarios). Exact-SHA verification: CI #571 passed all 10 CPython 3.11–3.15 × Ubuntu/Windows jobs on `8e32e066a2db79fccac7c52b89a537637883d7cb` (Ubuntu 481 passed; Windows 480 passed plus one intentional case-insensitive filesystem skip); CodeQL #380 completed both Python and GitHub Actions analysis on the same SHA. CodeQL completion does not imply zero alerts or completed triage. The digests detect accidental staged-file corruption, not an attacker able to rewrite both the manifest and staged files. Process-interruption and targeted ENOSPC tests do not qualify physical power loss, all low-storage conditions, network filesystems or Android storage durability.

## Strict NPC need and energy input validation

The `Person` constructor now rejects unknown need keys, non-integer and boolean need values, and energy values outside the integer range 0–100. The public `set_need` and `satisfy_need` mutation methods now reject booleans, floats, strings and out-of-range amounts rather than allowing invalid state or failing later with incidental type errors. Regression cases extend the existing bounded-need test method; the 481-test function inventory is unchanged. No save schema migration or NPC planner behaviour changed. Exact-SHA CI/CodeQL verification is tracked by the commit-level workflow results rather than pre-recorded here.


## Strict relationship input validation

The public `set_relationship` method now rejects non-string/blank dimensions and boolean, floating-point, string or out-of-range relationship values. The regression verifies rejected calls leave both relationship state and event history unchanged. Coverage extends the existing directed-relationship test, so the 481-test function inventory is unchanged. No relationship balance, persistence schema or save migration changed. Exact-SHA CI/CodeQL verification is tracked by the commit-level workflow results rather than pre-recorded here.


## Strict person identity and balance validation

The `Person` constructor now rejects non-string/blank identities and non-integer, boolean or negative money balances. This keeps the person ledger in integer cents and avoids malformed identities entering the world index. Regression cases extend the existing transaction atomicity test, leaving the 481-test function inventory unchanged. No ledger semantics or snapshot schema migration changed. Exact-SHA CI/CodeQL verification is tracked by the commit-level workflow results rather than pre-recorded here.


## Strict building definition validation

The `Building` constructor now rejects malformed identity/name/type fields, boolean or fractional capacities, non-positive capacity, and boolean, fractional or out-of-range condition values. Regression coverage extends the existing building-capacity test, leaving the 481-test function inventory unchanged. No occupancy, housing or persistence semantics changed. Exact-SHA CI/CodeQL verification is tracked by the commit-level workflow results rather than pre-recorded here.


## Strict job definition validation

The `Job` constructor now rejects malformed job identity/title/employer fields, non-integer or negative wage cents, invalid minimum-skill thresholds and malformed optional skill/business identifiers. Regression cases extend the existing hiring-qualification test, leaving the 481-test function inventory unchanged. No career progression, payroll or snapshot schema semantics changed. Exact-SHA CI/CodeQL verification is tracked by the commit-level workflow results rather than pre-recorded here.


## Strict product definition validation

The `Product` constructor now rejects malformed identity/name/category/unit fields, boolean/fractional/negative base prices, and non-mapping need-relief data. Existing need-relief range and integer-weight checks remain unchanged. Regression cases extend the existing product validation test, leaving the 481-test function inventory unchanged. No commerce pricing or save schema semantics changed. Exact-SHA CI/CodeQL verification is tracked by the commit-level workflow results rather than pre-recorded here.


## Strict business definition validation

The `Business` constructor now rejects malformed identity/name/sector fields, invalid optional owners, non-integer or negative capital/operating-cost cents, non-integer/out-of-range reputation and non-positive/non-integer service capacities. Existing inventory, prices, status and opening-hours checks remain unchanged. Regression cases extend the existing business validation test, leaving the 481-test function inventory unchanged. No economy balance, service dispatch or save schema semantics changed. Exact-SHA CI/CodeQL verification is tracked by the commit-level workflow results rather than pre-recorded here.


## Strict service definition and order validation

The `Service` constructor now rejects malformed identity/name/category fields, boolean or fractional durations and skill thresholds, invalid optional skill IDs, non-mapping materials and invalid material IDs/quantities. `ServiceOrder` rejects malformed required/optional IDs, non-integer or non-positive prices, invalid elapsed progress and unsupported statuses. Registration revalidates mutable service objects and rejects tampering before changing the catalogue or event log. Regression cases extend the existing service-progress test, leaving the 481-test function inventory unchanged. No queue, payment, dispatch or snapshot schema semantics changed. Exact-SHA CI/CodeQL verification is tracked by the commit-level workflow results rather than pre-recorded here.


## Strict lease and restock-order validation

Lease constructors now reject malformed identifiers, booleans/fractions in financial values and counters, invalid statuses, impossible/non-canonical dates and malformed settlement months. Restock-order constructors reject malformed IDs, non-integer quantities/costs, invalid statuses/payment IDs and malformed or naive timestamps. Monthly rent settlement and restock delivery revalidate records before applying financial or inventory effects. Regression cases extend existing lease and restock test methods; the test-function inventory and save schema remain unchanged.


## Strict legal-incident and work-task validation

Legal incidents now reject malformed IDs/types, boolean or out-of-range severity, invalid fines, malformed/duplicate witness IDs, naive/invalid timestamps and unsupported statuses. Work tasks reject malformed IDs, non-integer or non-positive durations/wages, invalid progress/status, malformed optional timestamps and payment transaction IDs. Existing work-task operations and legal-fine payment revalidate records before applying effects. Regression cases extend existing test methods; the test-function inventory and save schema remain unchanged.


## Strict social, household, storage and utility record validation

Interactables, storage containers, households, family links, consent requests and utility accounts now enforce explicit identifier, collection, numeric, timestamp and status invariants. High-impact operations revalidate mutable records before applying interactions, access changes, consent transitions, family-link changes or utility billing. Regression cases extend existing test methods; the test-function inventory and save schema remain unchanged.


## Strict route, weather and appliance record validation

Route graph records reject malformed identifiers, modes, non-integer distance/time, invalid flags and malformed traffic profiles. Weather states reject invalid region/condition, non-finite or out-of-range numeric values, invalid visibility and malformed timestamps; forecasts validate state and timezone-aware effective times. Appliances validate identifier fields, utility-rate mappings, state and usage remainders. Registration and operational entry points revalidate mutable records before route, weather or metering effects. Regression cases extend existing test methods; the test-function inventory and save schema remain unchanged.


## Route and weather revalidation at use time

Route lookup now revalidates all route nodes and edges, including endpoint references, before constructing the graph. Weather factors revalidate active weather state and forecast processing validates pending forecasts before applying them. This protects against post-registration mutation without changing simulation formulas or persistence schema. Existing route and weather test methods now include mutation regressions.


## Strict public-transport line and pass validation

Transit lines now enforce typed IDs, unique stop/day collections, positive integer segment and schedule values, boolean direction/closure flags and consistent closure metadata. Transit passes validate timezone-aware, ordered validity timestamps without leaking parser type errors. Journey planning, line closure/reopening and scheduled closure processing revalidate mutable records before planning or state changes. Regression cases extend existing transit test methods; no new test function or save-schema change.


## Strict vehicle and building occupancy validation

Vehicle identifiers and supported type/fuel values are explicitly typed; permitted driver IDs must be a unique list of non-empty strings. Building occupant IDs must be unique, typed and within capacity. Registration and high-impact vehicle operations revalidate mutable records before movement or money transfer; home assignment revalidates the destination building. Regression cases extend existing vehicle and building tests; no new test function or save-schema change.


## Strict business catalog, schedule and reorder validation

Business records now validate mapping types and keys for inventory, product/service prices, opening hours and reorder policies. Numeric fields reject booleans and malformed values; settlement dates and clock strings must be canonical. Reorder policies validate thresholds, target stock, unit cost, delivery duration and supplier account. Registration, business lookup and daily settlement revalidate mutable records before economic effects. Existing business test methods now include invalid collection and mutation cases; no new test function or save-schema change.


## Strict service-order lifecycle validation

Service orders now validate creation timestamps and enforce lifecycle-dependent fields: active/completed orders need an assigned worker and cancelled orders need a refund transaction. The shared order lookup revalidates mutable orders before assignment, progress and cancellation, and service definitions are revalidated before assignment/progress. Existing test methods include malformed timestamp and impossible lifecycle regressions; no new test function or save-schema change.


## Strict job and worker-registration validation

Job records now validate active-worker collection type, unique non-empty person IDs and existing job fields. Registration rejects unknown workers; hiring and work-task creation revalidate mutable jobs and employer references, and work-task lookup validates its referenced job before progress/payment. Existing tests include malformed worker collections and mutation-after-registration regressions; no new test function or save-schema change.

## DEC-040 workplace-attendance claim identity — source implementation

At the DEC-040/041 implementation checkpoint the source inventory contained **502 test functions** (438 kernel/bridge/domain, 42 save-store and 22 district-scenario tests). Twenty-one tests exercised the versioned workplace-attendance claim contract: canonical v1 claim IDs; strict stable person/building references; explicit half-open UTC intervals; separate positive/negative/unknown assertion polarity; deterministic assertion IDs; typed `asserts`/`supports`/`refutes`/`qualifies`/`mentions`/`unknown` event links; missing/duplicate event rejection; optional non-inferred source-account identity; detached DTOs; multiple claims referencing one event; and no World mutation or snapshot-schema change.

The factories are additive and non-persistent. No historical event is rewritten, no assertion event is emitted, NPC memories and behaviour are unchanged, and schema v28 remains intact. The DEC-040/041 source inventory was subsequently verified by CI #619 and CodeQL #428 on exact SHA `8b66ed8e2fdb5354d3a24f32691bc2bb3980a358`, with 502 tests across the full matrix. The later acquisition-provenance increment is reported separately below.

## DEC-042 acquisition provenance projection — current source inventory

The current unverified source inventory contains **519 test functions** (455 kernel/bridge/domain, 42 SaveStore and 22 scenario tests). Seventeen new regressions cover the read-only acquisition metadata projection: explicit co-located observation without sensory overclaim; separation of observer, account author, recipient and channel; validated ordered multi-hop relay lineage; missing, dangling, stale and cyclic/reversed paths; explicit inference and contestation source sets; unknown historical records; fail-closed duplicate IDs; frozen/detached DTOs; and event-history/snapshot non-mutation.

The preceding 502-test claim/assertion milestone was verified by CI #619 and CodeQL #428 on 8b66ed8e2fdb5354d3a24f32691bc2bb3980a358. The current 519-test source and DEC-042 provenance projection are now VERIFIED by exact-SHA CI #622 and CodeQL #431 on 611f1dcacb8f3e0b0b7d5339ed14e4b80395bfa7. The implementation is read-only and non-persistent; it does not change schema v28 or NPC behaviour. The implementation is read-only and non-persistent; it does not change schema v28 or NPC behaviour.

## DEC-043 claim-relative dependency classifier — current source inventory

The current source suite contains **541 test functions** (477 kernel/bridge/domain, 42 SaveStore and 22 scenario tests), including 22 DEC-043 regression cases. They cover separate causal-root/observer/information-path results; independent observers of one occurrence; shared relay authors and origins; convergent inference/contestation; explicit account IDs; unknown historical records; incomplete provenance; same-claim enforcement; graph bounds; and read-only snapshot behavior.

The last exact-SHA verified baseline remains CI #623 and CodeQL #432 on `ab121f3c608c0eecfcb267cfacd81ddd7eb3a278` with 519 tests. The 540-test source and DEC-043 implementation are pending their own full matrix and CodeQL on one exact SHA. A separate fast push-time workflow runs targeted modules on Ubuntu and Windows; the full 10-job matrix remains mandatory for core simulation changes, weekly, manually and before release.


## SaveStore filesystem harness

A repeatable runner, `scripts/save_store_qualification.py`, executes the existing SaveStore unittest module with Python temporary directories redirected into an operator-selected disposable workspace and emits a privacy-minimized JSON report. It explicitly distinguishes process-level regressions from physical durability claims. Six runner-contract tests are in `scripts/tests/test_save_store_qualification.py`. No physical power-loss, storage-controller or Android device qualification is claimed; those remain OPEN pending real target environments and controlled measurements.
