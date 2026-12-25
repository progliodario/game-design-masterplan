# Implementation Backlog / Registro attività di implementazione

**Status:** ACTIVE — prioritized work breakdown.  
**Scope note:** the repository now contains both the engine-independent Python reference simulation and the first Godot production-game bootstrap. The latter is not yet a verified build or integrated vertical slice; reference-kernel evidence does not prove production gameplay. The backlog below must be read with the prototype progress and limitations in prototype/reference_sim/README.md and docs/36_REFERENCE_PROTOTYPE_TEST_REPORT.md.

## 1. Working rules

- Every task has a dependency and a test.
- Implement the smallest end-to-end slice first.
- Keep engine-specific presentation separate from authoritative simulation data.
- Prefer local/offline workflows and free tools.
- Paid dependencies, services, assets and subscriptions are not authorized; use free alternatives and do not request spending approval.
- A task is complete only when implemented, tested proportionally and documented.
- Production-game work outranks more Python reference features; tests protect gameplay rather than replace it.
- Batch compatible player-facing features into working vertical increments; maintain a runnable build.
- Device-dependent performance gates remain open without hardware but do not block engine bootstrap or independent gameplay.

## 2. Epic P0 — Production game and first playable slice (highest priority)

The production game is the primary deliverable. This epic takes precedence over additional reference-kernel features unless one is a proven blocker for a listed gameplay task.

| ID | Task | Dependency | Completion evidence |
|---|---|---|---|
| P0-001 | Select a provisional production engine autonomously; record official toolchain/licensing/platform evidence and unknowns | DEC-038 | Decision record; no invented device benchmark |
| P0-002 | Create the real engine project, source/content layout, pinned toolchain and clean-checkout setup | P0-001 | Project opens and builds on available host |
| P0-003 | Create a compact original 3D district blockout with collision and one enterable space | P0-002 | Playable scene launches |
| P0-004 | Implement player character, input, third-person camera, movement and collision | P0-002 | Character controllable in game |
| P0-005 | Implement contextual interaction, one usable object, HUD and pause menu | P0-004 | End-to-end interaction works |
| P0-006 | Implement one visible NPC with navigation, simple daily routine and interaction | P0-003, P0-004 | NPC moves and reacts in game |
| P0-007 | Connect production adapter to existing SimulationBridge without duplicating authoritative rules | P0-002, P0-005 | Real engine commands/read models round-trip |
| P0-008 | Implement minimal save/load for player and district state | P0-007 | Restart and reload preserve the slice |
| P0-009 | Build integrated Windows/Android vertical slice and profile available hardware | P0-003–P0-008 | Reproducible builds; device evidence recorded separately |
| P0-010 | Expand slice with work, economy, relationships, time/weather, transport and denser NPC cast | P0-009 | One coherent short playable day |

**Partial production progress:** the Godot prototype now has five host-side player needs, home activities, a starter wallet, a 30-minute paid district shift and optional multi-slot persistence. This does not close P0-010: connect the player to kernel-authoritative identity/transactions, then add purchases/inventory and persistent relationships. Exact-SHA gameplay smoke is pending.

**Batching rule:** combine related tasks where dependencies allow (for example P0-003 + P0-004, then P0-005 + P0-006). Do not split every component into a separate session or commit. Keep a working build after each coherent increment.

## 3. Epic A — Project foundation

| ID | Task | Dependency | Completion evidence |
|---|---|---|---|
| A-001 | Select engine after benchmark gate | None | Decision record with Windows/Android evidence |
| A-002 | Establish repository layout and build instructions | A-001 | Clean checkout builds |
| A-003 | Define coding/data conventions | A-001 | Lint/schema checks |
| A-004 | Add automated test harness | A-002 | Test suite runs locally |
| A-005 | Add content/license manifest | A-002 | Validation script passes |

## 4. Epic B — Simulation kernel

| ID | Task | Dependency | Completion evidence |
|---|---|---|---|
| B-001 | Stable entity ID service | A-003 | Duplicate-ID test |
| B-002 | World clock/calendar | B-001 | Deterministic time tests |
| B-003 | Typed event model and event log | B-001 | Cause-chain test |
| B-004 | Data schema versioning | B-001 | Invalid schema rejected |
| B-005 | Snapshot save/load | B-004 | Round-trip persistence tests |

## 5. Epic C — Player and world interaction

| ID | Task | Dependency | Completion evidence |
|---|---|---|---|
| C-001 | Character movement and camera | A-001 | Input and collision tests |
| C-002 | Context interaction resolver | B-003, C-001 | Preconditions and outcome tests |
| C-003 | Basic interactable object definitions | C-002 | Data validation |
| C-004 | Building/room graph | B-001 | Interior traversal tests |
| C-005 | Access and ownership evaluation | C-004, B-003 | Permission scenario tests |

## 6. Epic D — Autonomous inhabitants

| ID | Task | Dependency | Completion evidence |
|---|---|---|---|
| D-001 | NPC persistent profile | B-001, B-005 | Save/load identity test |
| D-002 | Needs and daily schedule | B-002, D-001 | Long-run schedule test |
| D-003 | Basic goal and plan selection | D-002 | Replanning test |
| D-004 | Memory and knowledge provenance | B-003, D-001 | No-omniscience test |
| D-005 | Simulation LOD transfer | D-003 | Promotion/demotion continuity test |

## 7. Epic E — Work, economy and social life

| ID | Task | Dependency | Completion evidence |
|---|---|---|---|
| E-001 | Transaction ledger and wallet | B-005 | Reconciliation test |
| E-002 | Data-driven occupation definitions | E-001 | Schema and catalogue test |
| E-003 | Work task loop and wage payment | E-002, C-002 | End-to-end workday test |
| E-004 | Relationship graph | D-001, B-003 | Asymmetric bond persistence |
| E-005 | Social interaction and memory updates | E-004, D-004 | Conversation consequence test |

## 8. Epic F — Environment and platform

| ID | Task | Dependency | Completion evidence |
|---|---|---|---|
| F-001 | Day/night and weather state | B-002 | Time/weather deterministic test |
| F-002 | Weather presentation and audio | F-001, A-001 | Platform visual/audio test |
| F-003 | Windows package | A-001 | Clean install smoke test |
| F-004 | Android package | A-001 | Install/resume smoke test |
| F-005 | Performance benchmark scene | F-003, F-004 | Repeatable report |

## 9. Critical path

A sensible initial sequence is:
A-001 → A-002/A-004 → B-001/B-002/B-003/B-004 → B-005 → C-001/C-002/C-004 → D-001/D-002 → E-001/E-003/E-004 → F-001 → F-003/F-004 → F-005.

Do not start mass population, full world generation or advanced institutions before this path is stable.

## 10. Definition of done

A task is done only when:
- code or content is present in the project;
- acceptance tests pass;
- performance impact is measured where relevant;
- save compatibility is addressed;
- documentation is updated;
- known limitations are recorded;
- the result is reproducible from a clean checkout.

## 11. Current state

The repository is now both a design masterplan and a working, engine-independent Python reference prototype. The benchmark process now has a versioned report template, a machine-readable run manifest template and CSV headers for frame timing, memory, simulation and Android thermal telemetry. These are capture formats only: no physical benchmark result exists until packaged candidate builds are measured. The prototype implements and tests selected systems for world time, entity identity, causal events, needs, NPC activities and commutes, relationships, family links, work tasks, business operations, inventories, households, housing, utilities, weather, road routing, vehicles, scheduled public transport, persistent snapshots and local save slots. The latest reference schema is v28; the detailed verified test count is recorded in the test report and CI.

The following are still **not** complete: final engine selection, engine project and build pipeline, playable character controller, rendered world, animation/audio/UI, region streaming, production NPC simulation LOD, Windows/Android packages, device performance qualification and the integrated playable vertical slice. The reference prototype must not be presented as the final game.

### 10.1 Reference-kernel tasks already implemented

The following original backlog goals now have working reference-kernel equivalents and regression tests: B-001 stable person/entity identity, B-002 world clock, B-003 causal event records, B-004 versioned world snapshots and migrations, B-005 snapshot persistence plus local SaveStore slots, D-001 persistent NPC profiles, D-002 needs/schedules, E-001 ledger transactions, E-003 structured work-task lifecycle, E-004 directed relationship dimensions, F-001 simulation weather/time. Their engine-level integration, larger-scale stress tests and vertical-slice acceptance remain open.

### 10.2 Immediate next engineering priorities

The ordered phase sequence is centralized in [ROADMAP_TO_COMPLETION.md](../ROADMAP_TO_COMPLETION.md). DEC-038 delegates internal design and implementation decisions to the agent; physical evidence and resource constraints remain real gates.

1. **Claim identity, acquisition provenance and dependency (DEC-040–043): VERIFIED.** The immutable claim/assertion contract, read-only acquisition provenance and three-valued claim-relative dependency classifier pass the 542-test full matrix and CodeQL on exact SHA `16bd11c3fb7aec704a5505971ddeb8bb41341cc8` (CI #630, CodeQL #452).
2. **SaveStore qualification harness: IMPLEMENTED and CI-exercised.** The repeatable runner uses a disposable caller-selected workspace, records privacy-minimized environment/results and fails closed if the two process-crash regressions are absent. CI #630 exercised it on ephemeral Ubuntu/Windows volumes. Physical power-loss, target-device storage-provider and network-filesystem qualification remain OPEN.
3. **Contextual source reliability (DEC-045): VERIFIED.** The read-only, domain/channel/time-scoped calibration projection and 24 focused regressions passed full matrix CI #635 and CodeQL #465 on exact SHA `0c27720ae58099f250400fa07a403a51d2bba09b`. No universal score, truth adjudication or behavioural effects.
4. **Engine feasibility:** prepare comparable benchmark workloads under documents 34 and 73. Generic Windows hardware profiles and the Android reference device require real target evidence; the Windows reference hardware remains OPEN and Unreal Engine 5.9 remains PROPOSED until benchmark evidence supports an autonomous selection.
5. **Production path:** after the engine decision and required target qualification, follow the ordered production-project, adapter, vertical-slice, scale, platform-build and release gates in ROADMAP_TO_COMPLETION.md.

Do not begin mass world population, large-scale content generation or hundreds of deeply simulated jobs before the playable vertical slice and its performance budgets are stable.


### 10.3 Engine-neutral host boundary — reference v1.2

A first reversible boundary is now implemented in `prototype/reference_sim/src/lifesim/engine_bridge.py` and specified in [document 74](74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md). It exposes authoritative clock reads, whole-minute advancement, bounded causal-event pages and detached snapshots without binding the kernel to Unreal, Godot or another engine.

Reference façade v1.2 exposes five validated player/NPC commands, compact person reads, and bounded nearby-entity/interaction-option pages. Stable command IDs are fingerprinted and their receipts persisted in the event log, making retries idempotent after snapshot restore. The production engine bridge, kernel-owned persistence port, save-slot UI and packaged host remain incomplete; SaveStore is still used directly by the reference Python prototype.


### 10.4 Kernel-owned persistence port — reference v1.3

Implemented in `prototype/reference_sim/src/lifesim/persistence.py` and specified in [document 74](74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md). `SimulationPersistence` exposes save/load/list/delete/autosave through a `SimulationBridge`, while delegating all envelope, checksum, migration, backup recovery, slot naming and cross-process locking behaviour to the existing `SaveStore`. Loading creates a fresh bridge and rebuilds command idempotency from the persisted event log. Eight focused regression tests cover the host-facing lifecycle. This is still a Python reference service, not an engine plugin or production storage qualification.


### 10.5 Interruptible NPC activities — reference increment

The reference kernel now exposes `World.interrupt_activity(person_id, reason)` for active personal activities. It emits a causal interruption event, records elapsed and remaining minutes, clears the activity without applying its completion effects, and permits the existing need planner to select a replacement action. Four regressions cover interruption event data, validation, no premature product/need effects and replanning to a higher-priority need. This is not yet a full goal/plan queue or a knowledge-provenance system.


### 10.6 Explainable NPC activity selection — reference increment

Added a read-only `World.explain_autonomous_activity(person_id)` query. It reports occupancy blockers, all six ordered need/activity candidates, threshold and location/resource failures, selected product or social target, and the same deterministic priority choice used by `plan_autonomous_activity`. The planner now consumes that explanation result, keeping a single source of truth for selection. Six regression tests cover read-only behaviour, fallback after an unavailable higher-priority need, location constraints, stable social target choice, occupied-person blockers and deterministic product tie-breaking. This is decision transparency, not persistent memory or a full goal queue.


### 10.7 Host read model for explainable NPC activity — reference v1.4

Added `SimulationBridge.read_activity_plan(person_id)`, a locked, detached read-only DTO over the kernel's explainable need planner. Three regression tests cover selected-plan fidelity, non-mutation, unknown/blank IDs and nested-data isolation. The host can inspect the same decision trace the planner uses without receiving live domain objects. This remains a reference Python contract, not an engine plugin.


### 10.8 Event-backed NPC memory evidence — reference v1.5

Added `SimulationBridge.read_memories(person_id, limit=64)` as a bounded, locked and detached projection of the person's existing causal-event references. It preserves event sequence, timestamp, kind, cause, participants and payload while explicitly labelling provenance only as `participant_event`; this does not assert conscious observation or understanding. Confidence is null and retention is the current event-log lifetime rather than invented heuristics. Two regression tests cover evidence fidelity, detachment, validation and dangling references. The legacy string-ID memory storage and snapshot schema remain unchanged. Communication/inference knowledge, confidence calibration, decay and long-run memory behaviour remain open.


### 10.9 Explicit NPC memory communication — reference v1.6

Added a sixth idempotent bridge command, `share_memory`, backed by `World.share_memory`. The kernel validates distinct co-located people, source-event existence and sender possession before emitting a causal communication event with detached source evidence. `read_memories` classifies that event as `communication` without fabricating confidence. Two regressions cover successful transfer/readback/idempotent retry and rejection of remote, unowned and missing evidence. The snapshot schema remains v28. Phone/online communication, inference, rumour distortion and retention/decay remain open.


### 10.10 Direct NPC observation provenance — reference v1.7

Added the seventh idempotent bridge command, `observe_event`, backed by `World.observe_event`. It accepts only a current-tick event with at least one participant, requires a non-participant observer co-located with every source participant, and emits `npc.memory_observed` with detached source evidence. `read_memories` labels the resulting record `observation`, distinct from `participant_event` and `communication`. Two tests cover successful readback/idempotent retry and rejection of remote, stale and participant observations. No schema migration: snapshot remains v28. Sensory range/occlusion/attention, inference, rumour distortion, confidence calibration and retention/decay remain open.


### 10.11 Memory evidence payload hardening

Centralized JSON-safe detachment for source payloads used by `share_memory` and `observe_event`. Unsupported Python objects, non-finite numeric values and cyclic structures now fail as a stable `ValueError`, which the bridge converts into its ordinary rejected-command receipt. A regression verifies both transfer paths reject malformed evidence without partial memory events. Snapshot schema remains v28.


### 10.12 Bounded NPC memory history pagination — reference v1.9

Extended `SimulationBridge.read_memories` with an optional exclusive `before_sequence` cursor and `next_before_sequence` response. The default continues returning the latest bounded page; clients can pass the returned cursor to walk backwards through older evidence. Cursor validation is strict, records remain chronological within pages, and all memory references are checked for dangling IDs even when outside the current page. Two regressions cover multi-page traversal without gaps/duplicates and invalid/empty cursors. No schema migration or mutation.


### 10.13 Bounded intermediate memory for history pagination

Optimized `SimulationBridge.read_memories` to retain only the newest eligible page while scanning the person's references. Detached DTO buffering is now bounded by the requested `limit` instead of growing with the full personal history; the world event-ID index and full dangling-reference validation remain proportional to their source collections. Extended the existing pagination regression to append a new event between page requests and prove that previously issued exclusive cursors still return the same older history while a fresh latest-page read sees the append. No new test case or save-schema change is introduced.


### 10.14 Content provenance manifest and validation gate — A-005 reference implementation

Added an initially empty `content/manifest.json`, a versioned JSON Schema contract, and a dependency-free validator. It enforces stable case-insensitive unique IDs, required provenance/license/review metadata, supported platforms and dependency integrity; third-party assets require a traceable HTTP(S) source and a specific license identifier. Eleven focused unit tests cover valid original/third-party records and malformed IDs, license placeholders, source URLs, dependencies, platforms and types. The validator is part of repository integrity CI. The catalogue remains empty; no imported asset or license approval is claimed.


### 10.15 Evidence-linked NPC inference hypotheses — reference increment

Added `World.infer_memory` and the eighth idempotent host command, `infer_memory`. It accepts two to eight distinct event IDs already held by the NPC, captures detached causal source evidence, and emits `npc.memory_inferred` with an explicit hypothesis status. `read_memories` exposes `inference` provenance. Existing `share_memory` can relay an inference, retaining the original inference event kind/status inside the communication evidence. Three regressions cover source ownership/validation, idempotent inference, detached evidence and relay without upgrading a hypothesis to fact. No save-schema migration; automatic inference, confidence calibration, contradiction resolution and behavioural integration remain open.


### 10.16 Explicit NPC counter-evidence and unresolved contestation — reference v1.9

Added `World.contest_memory` and the ninth idempotent host command. It accepts an owned inference hypothesis and one to eight distinct counter-evidence events already held by the same NPC. The new `npc.memory_contested` event stores detached evidence on both sides and explicit `epistemic_status=contested`, `resolution_status=unresolved`; the original hypothesis remains immutable. The memory read model labels `contestation` provenance. Four regressions cover source ownership/type/shape, malformed evidence without partial append, readback/idempotency and communication relay without automatic resolution. No schema migration; evidence weighting, confidence, automatic adjudication and behavioural integration remain open.


### 10.17 Bounded NPC rumour lineage — reference v1.10

Extended `share_memory` to retain `root_source_event_id`, ordered `lineage_event_ids` and `transmission_depth`. Relayed communication inherits its original root and appends the immediate source event to the chain; the chain is capped at eight hops. Invalid/duplicate lineage is rejected before any event append, while older shared records without lineage fields receive a conservative two-element fallback on their next relay. Three regressions cover lineage across two people, maximum-depth rejection and malformed stored lineage. Repeated retellings therefore remain traceable to their source rather than being mistaken for independent root events. Semantic distortion and evidence independence remain future work.


### 10.18 Sender-authored NPC retelling variants — reference v1.11

Extended the existing in-person share_memory command with an optional structured account (paraphrase, summary or uncertain). The canonical source payload remains detached and unchanged; the ordered retelling history records each reporter and the immediate communication event used as its basis. A relay inherits history, while a new account appends rather than overwrites. The history is capped at eight entries and each account content object at 16 KiB. Four regressions cover source preservation/readback detachment, inheritance and appended variants across a relay chain, malformed input atomicity and malformed stored-history rejection. This does not simulate automatic semantic drift, truth, belief, credibility or independent corroboration. Multi-recipient propagation is implemented in v1.12 below.


### 10.19 Bounded multi-recipient NPC memory propagation — reference v1.12

Added `World.share_memory_many` and the tenth idempotent host command, `share_memory_many`. A single sender can fan out an owned event to two through eight distinct co-located recipients. All recipient identities, locations and source ownership are validated before the first delivery; each recipient receives a separate communication event and detached retelling history, preserving a common root with recipient-specific event lineage. Stable command IDs prevent duplicate fan-out on retry. Two regressions cover the full eight-recipient fan-out limit, per-recipient readback, retry, converging relay branches and invalid-target atomicity. No evidence is automatically counted as independent: branches retain their common root and distinct lineage. Confidence, semantic drift, corroboration and adjudication remain open.


### 10.20 Causal source-root reconciliation in NPC memory — reference v1.13

Extended the detached read_memories projection with recursively resolved, ordered and deduplicated source_root_event_ids plus distinct_source_root_count. Communication and observation records resolve to the underlying source event; inference records union their cited roots; contestation records expose hypothesis-side and counter-evidence roots separately while retaining unresolved status. Convergent relay branches from one root count once. Malformed, dangling and cyclic evidence references are rejected. Four regressions cover convergent branches, genuinely distinct roots, two-sided contestation and cycle rejection. This is provenance accounting, not independence detection: distinct roots do not imply independent witnesses and the count is not confidence or a corroboration score. No save-schema migration.


### 10.21 Conservative evidence-dependence semantics — design contract

Added [document 75](75_NPC_EVIDENCE_INDEPENDENCE_AND_SOURCE_RELIABILITY.md), defining claim-relative, dimension-specific three-valued dependency (dependent, independent, unknown) across causal roots, observers, information paths, incidents and instruments/channels. The contract separates event/root/account/observer/incident/transmission/claim identities; handles common incidents without collapsing independent observers; requires affirmative provenance before declaring independence; and prohibits repetition counts, root counts or majority vote from becoming confidence. Source reliability is explicitly domain/channel/time scoped and separates honesty, competence, recall, access and communication fidelity. This is a proposed design contract only: no classifier, numeric reliability, confidence, automatic adjudication, behavioural effect or save-schema change is implemented. Next implementation work must begin with claim/incident identity and explicit observation/acquisition metadata, then a read-only dependency classifier with fail-closed unknown semantics and adversarial tests.


### 10.22 Claim identity and incident-link semantics — design contract

Added [document 76](76_NPC_CLAIM_IDENTITY_AND_INCIDENT_LINK_SEMANTICS.md) as a prerequisite to evidence-dependence implementation. It separates normalized claim identity, individual claim assertions, event-log records, incident identities and explicit evidence links; defines typed claim dimensions and versioned canonicalization boundaries; keeps assertion polarity outside claim identity while retaining object/value inside it; distinguishes event timestamps from claim validity scopes; and constrains polarity-based contradiction checks to the same claim under compatible scopes. It explicitly prevents free-text/fuzzy matching, event-root-to-incident inference and generalization of the legal-access subsystem's incident ID. This is a PROPOSED design contract only: no claim model, link graph, NLP extraction, runtime API, save migration, adjudication or NPC behaviour is implemented. Next step remains owner-gated approval of a bounded claim vocabulary and one narrow domain before any implementation.


### 10.23 Iterative NPC evidence-graph traversal — reference hardening

Replaced recursive source-root resolution in `SimulationBridge.read_memories` with iterative depth-first traversal and a per-read memo table. Deep inference/contestation chains no longer depend on Python's recursion limit; shared evidence subgraphs are resolved once per read. Existing ordered root deduplication, separate hypothesis/counter roots, and fail-closed unknown/malformed/dangling/cycle behavior are retained. Added a 1,100-edge inference-chain regression. This is a read-path robustness/performance change only: no epistemic semantics, public DTO fields, event payloads, persistence or snapshot schema changed.


### 10.24 Windows SaveStore lock contention beyond the CRT retry ceiling

The Windows SaveStore path no longer uses `msvcrt.LK_LOCK`, whose documented ten one-second attempts can fail while a legitimate long-running writer still owns the lock. It now uses `LK_NBLCK` with 50 ms retries for `EACCES` only; unrelated errors propagate immediately. A deterministic regression exercises twelve contention responses followed by acquisition and confirms invalid-descriptor errors are not swallowed. POSIX `flock` behavior, save format, lock scope and persistence schema are unchanged. Network filesystems and Android durability remain unqualified.


### 10.25 Journaled autosave recovery — fail-closed validation

Added negative tests for malformed journal JSON, missing staging directories and missing staged recovery copies. Each test confirms that SaveStore raises `SaveIntegrityError`, preserves the journal for diagnosis and does not overwrite the affected current slot file. Corrected the validation matrix to reflect that process-interruption recovery is implemented; remaining gaps are physical power-loss, low-storage and network-filesystem qualification. No save envelope, slot naming, world schema or runtime gameplay behavior changed.


### 10.26 Autosave recovery under simulated low storage

Added two deterministic ENOSPC regressions. A failure while copying the pre-rotation staging snapshot occurs before journal publication and must leave all existing autosave generations intact; the next locked operation reclaims the orphan staging directory. A failure while fsyncing a restored rollback copy must retain the journal and staged originals, leave the current target unchanged, and permit a later recovery retry. No save format, snapshot schema, autosave retention policy or gameplay behavior changed. These targeted fault injections do not qualify arbitrary storage exhaustion or physical power loss.


### 10.27 Autosave recovery preflight before mutation

Recovery now validates every journal-listed staging copy and every live autosave destination in a complete first pass, before replacing or deleting any autosave path. This closes a partial-rollback edge case where a missing later staged copy could be discovered after an earlier generation had already been restored. Added a multi-entry regression that verifies both current target files remain byte-for-byte unchanged when the second staged copy is absent. The journal and staging directory remain for diagnosis. No save schema, envelope, retention or gameplay behavior changed.


### 10.28 Autosave recovery destination-type preflight

Added a second multi-entry regression for a non-regular live destination. Even with valid staged copies, a directory at a later autosave target must be rejected during the preflight pass before any earlier target is replaced. The test verifies the earlier file remains unchanged and journal/stage are retained. This complements the missing-later-staged-copy case and verifies both halves of the recovery preflight.


### 10.29 Strict NPC need input validation

Hardened the `Person` constructor and public need-mutation methods against non-integer, boolean, out-of-range and unknown need values. `set_need` now accepts only integer values from 0 to 100; `satisfy_need` accepts only non-negative integer amounts. The constructor also validates its energy mirror and rejects unknown need keys before filling omitted known needs with zero. Regression coverage extends an existing test method, so the published test-function inventory is unchanged. No snapshot schema or gameplay priority changes.


### 10.30 Strict relationship input validation

Hardened `World.set_relationship` so relationship dimensions must be non-empty strings and relationship values must be non-boolean integers in the inclusive 0–100 range. Invalid calls are rejected before relationship state or event history is changed. Regression cases extend the existing directed-relationship test; no save schema, relationship model or social-interaction balance changed.


### 10.31 Strict person identity and balance validation

The `Person` constructor now validates that person IDs are non-empty strings and balances are non-boolean integers of non-negative cents. This prevents malformed identifiers and fractional/boolean balances from entering the authoritative ledger state. Regression cases extend the existing insufficient-funds transaction test; no transaction rules, save schema or test-function count changed.


### 10.32 Strict building definition validation

The `Building` constructor now requires non-empty string identity/name/type fields, a positive non-boolean integer capacity and an integer condition in the inclusive 0–100 range. This prevents fractional occupancy thresholds and invalid condition state from entering the world model. Regression cases extend the existing building-capacity test; no housing rules, snapshot schema or test-function count changed.


### 10.33 Strict job definition validation

The `Job` constructor now requires non-empty string identity/title/employer fields, a non-negative integer wage in cents, an integer minimum-skill threshold in 0–100, and valid optional skill/business identifiers. This prevents fractional wage accounting and invalid qualification thresholds from entering job definitions. Regression cases extend the existing hiring-qualification test; no career progression rules, save schema or test-function count changed.


### 10.34 Strict product definition validation

The `Product` constructor now requires non-empty string identity/name/category/unit fields, a non-negative integer base price in cents and a mapping for need relief. Existing per-need validation and non-negative integer weight validation remain in force. Regression cases extend the existing invalid-need-relief test; no commerce pricing rules, snapshot schema or test-function count changed.


### 10.35 Strict business definition validation

The `Business` constructor now requires non-empty string identity/name/sector fields, a valid optional owner, non-negative integer-cent capital and operating costs, integer reputation in 0–100, and positive integer service/queue capacities. Existing inventory, price, status and opening-hours validation remains in place. Regression cases extend the existing business validation test; no economy balance, save schema or test-function count changed.


### 10.36 Strict service definition and order validation

The `Service` constructor now validates non-empty string identity/name/category fields, positive integer duration, an optional non-empty required-skill identifier, an integer skill threshold in 0–100, and a mapping of non-empty product IDs to positive integer quantities. `ServiceOrder` now validates all required and optional identifiers, positive integer-cent prices, non-negative integer progress and a supported string status. `World.add_service` revalidates mutable service objects before registration, rejecting post-construction tampering without appending an event. Regression cases extend an existing service-progress test; queue, payment, dispatch and snapshot semantics are unchanged, as is the test-function count.


### 10.37 Strict lease and restock-order validation

Lease records now require non-empty string identifiers, strict integer-cent financial values and counters, supported string statuses, canonical ISO dates and real YYYY-MM settlement months. Restock orders now require non-empty identifiers, strict positive integer quantities/costs, supported statuses, valid optional payment IDs and ordered timezone-aware timestamps. Monthly rent settlement and restock delivery revalidate mutable records before changing balances, arrears, inventory or event history. Regression cases extend existing lease and restock tests; no new test function or save-schema change.

### 10.38 Strict legal-incident and work-task validation

Legal incidents now validate required identifiers, incident type, non-boolean severity, positive integer-cent fines, unique non-empty witness IDs, timezone-aware timestamps and supported statuses. Work tasks now validate identifiers, strict integer duration/wage/progress, supported statuses, optional timestamps and payment transaction IDs. Work-task access and legal-fine payment revalidate mutable records before changing progress, money, status or event history. Regression cases extend existing test methods; no new test function or save-schema change.

### 10.39 Strict social, household, storage and utility record validation

Interactables, storage containers, households, family links, consent requests and utility accounts now validate identifiers and collection types explicitly, reject boolean/fractional numeric impostors where relevant, and validate timestamps/statuses. World registration and high-impact interaction, storage, consent, family-link and utility operations revalidate mutable records before changing state, balances, inventory or event history. Regression cases extend existing test methods; no new test function or save-schema change.

### 10.40 Strict route, weather and appliance record validation

Route nodes and edges now validate identifiers, labels, endpoint/mode collections, non-boolean integer distances and durations, direction/closure flags and traffic profiles. Weather states and forecasts validate bounded finite numeric values, visibility, region IDs and timezone-aware timestamps. Appliances validate IDs, usage-rate mappings, state and remainder mappings. World registration, weather application and appliance operations revalidate mutable records before route, environment, or utility effects. Regression cases extend existing tests; no new test function or save-schema change.

### 10.41 Route and weather revalidation at use time

Route lookup now revalidates every registered node and edge and confirms endpoint references before building the path graph. Weather-derived route calculations revalidate active weather states, and pending forecasts are revalidated before they can be applied. This closes mutation-after-registration gaps without changing route costs, weather formulas, event schemas or save versions. Regression cases extend existing route and weather tests.

### 10.42 Strict public-transport line and pass validation

Transit lines now validate string identifiers, stop and segment collections, unique weekdays, schedule/fare integer fields, boolean direction/closure flags and consistent closure metadata. Transit passes safely parse ordered timezone-aware validity intervals. Registration, journey planning, line closure/reopening and scheduled closure processing revalidate mutable transit records before planning or changing service state. Existing transit tests include malformed collection, flag and timestamp regressions.

### 10.43 Strict vehicle and building occupancy validation

Vehicles validate all string identifiers, supported types, fuel/condition/odometer fields and unique permitted-driver IDs. Buildings validate occupant collection types, unique person IDs and capacity. World registration and vehicle driving/refueling/repair revalidate mutable records before financial or movement effects; home assignment revalidates the target building. Regression cases extend existing vehicle/building tests.

### 10.44 Strict business catalog, schedule and reorder validation

Businesses validate mapping types and keys for inventory, product/service prices, opening hours and reorder policies; reject boolean or invalid numeric values, malformed ISO settlement dates and non-canonical clock strings. Reorder policies validate all thresholds, quantities, delivery duration and supplier account IDs. Business registration, lookup and daily settlement revalidate mutable business records before economic effects. Existing business tests include malformed collection and post-registration mutation regressions.

### 10.45 Strict service-order lifecycle validation

Service orders validate creation timestamps and lifecycle-dependent fields: in-progress/completed orders require an assigned worker, while cancelled orders require a refund transaction. Service-order lookup revalidates mutable orders before assignment, progress and cancellation; service definitions are revalidated before assignment/progress. Existing service-order tests include malformed timestamps and impossible state combinations.


### 10.46 Strict job and worker-registration validation

Jobs validate active-worker collection types, unique person IDs and required fields. Job registration rejects unknown workers; hiring and work-task creation revalidate mutable job records and business references before employment effects. Work-task lookup also validates the referenced job before progress or payment. Existing hiring/work-task tests cover malformed worker lists and mutation-after-registration.

### 10.47 Versioned NPC workplace-attendance claim and assertion identity

Implemented the DEC-040 workplace-attendance vocabulary in `lifesim.claims`: immutable claim and assertion DTOs, fixed namespace/predicate, canonical SHA-256 claim/assertion IDs, half-open UTC validity, separate assertion polarity, optional explicit source-account identity, and typed event-to-claim relations. World-aware factories reject unknown person/building/event references, duplicate event links and malformed timestamps. The factories do not append events, alter NPC memories, persist runtime records or change snapshot schema v28. Twenty-one deterministic regressions cover identity, validation, explicit links, detached DTOs and compatibility. Observer/acquisition metadata and dependency classification remain subsequent tasks under document 75; durable assertion storage is explicitly not claimed.

### 10.48 Read-only NPC acquisition provenance projection

Implemented DEC-042 as a detached typed read-model over explicit npc.memory_observed, npc.memory_shared, npc.memory_inferred and npc.memory_contested event records. It preserves observer, account author, recipient, channel, source-event sets and relay lineage as separate fields; validates copied snapshots and each explicit relay hop; and distinguishes complete/incomplete/unknown provenance plus complete/incomplete/unknown/not-applicable information paths. It never infers sensory perception, comprehension, account truth or independence, and it never repairs historical lineage. Missing legacy paths remain unknown; dangling or malformed paths remain incomplete. Seventeen deterministic regressions cover explicit record types, multi-hop path validation, source-snapshot mismatches, missing metadata, unknown events, DTO detachment and no-mutation/schema-v28 compatibility. The claim-relative dependency classifier under document 75 is the next task.

### 10.49 Claim-relative evidence dependency classifier

Implemented DEC-043 in `lifesim.dependencies` as a bounded, read-only comparison of two assertions for the same canonical workplace-attendance claim. The immutable assessment reports separate `dependent / independent / unknown` relations for causal root, direct observer and information path; incident and instrument/channel remain unknown until authoritative identity fields exist. Concrete shared identities establish dependency; disjoint IDs establish independence only when both relevant provenance projections are complete. Direct observers of the same occurrence can be independent witnesses while sharing the same causal root. Relay/inference authors are not misclassified as observers. The classifier does not infer truth, incident identity, reliability, confidence or behavioural effects, and it preserves schema v28. Twenty-two targeted regressions were added; the 541-test source is verified by CI #626 and CodeQL #435 on exact SHA `9894d10948e4990ec44f51e428701d880295d73a`.

### 10.50 Risk-based verification policy (DEC-044)

Adopted a two-speed verification workflow. Localized code/test changes use compile plus the affected deterministic test group; documentation/configuration changes use snapshot/integrity checks; changes to persistence, kernel, bridge, provenance, dependency semantics, validators and CI retain the full cross-platform gate. The full matrix also runs weekly and on demand. This is a scheduling optimization, not a reduction in acceptance criteria: a predicted pass is never recorded as evidence, and high-risk milestones still require the complete exact-SHA matrix and CodeQL.

### 10.51 Cross-process SaveStore delete/write serialization

Added a deterministic subprocess regression that pauses a writer inside the atomic temp-file/replace window, starts a concurrent deleter, and verifies that the shared advisory lock serializes deletion after the completed write so no slot can be resurrected. The test is isolated to the SaveStore group and does not change the save envelope or world schema. Fast targeted validation #11 passed all 43 SaveStore tests on Ubuntu and 42 plus one intentional filesystem skip on Windows; CodeQL #443 completed on the same exact SHA. This is process-level locking evidence only, not physical power-loss or filesystem durability qualification.


## 12. Production game checkpoint — 2026-12-24

| Task | Stato | Evidenza presente | Verifica ancora richiesta |
|---|---|---|---|
| P0-001 | PROVISIONAL SELECTION — DEC-047 | Godot 4.8-stable Standard/GDScript selezionato per bootstrap; Unreal 5.9 resta alternativa | Benchmark comparativo su build pacchettizzate e device reali |
| P0-002 | IMPLEMENTED — VALIDATION PENDING | Progetto production/godot/, versione pin, scena e istruzioni riproducibili | Headless editor import, gameplay smoke e build host sullo SHA esatto |
| P0-003 | IMPLEMENTED — VALIDATION PENDING | District blockout procedurale, casa/interior semplice, collisioni, park/street | Avvio e traversal manuali; controllare collisioni e dimensioni |
| P0-004 | IMPLEMENTED — VALIDATION PENDING | CharacterBody3D, movimento, sprint/salto, camera terza persona, mouse/touch look | Headless smoke e manuale su Windows/Android |
| P0-005 | PARTIAL | Porta interagibile, HUD, pausa e menu save/load | Interaction framework riutilizzabile, feedback/accessibilità e test manuale |
| P0-006 | PARTIAL | NPC visibile con waypoint routine e breve dialogo | Navigazione e routine kernel-backed via SimulationBridge |
| P0-007 | OPEN | Contract reference esistente; Godot host bootstrap | Adapter di produzione e round-trip comando/read model |
| P0-008 | PROTOTYPE ONLY | Salvataggio JSON locale versionato di posizione/porta/waypoint | SaveStore/SimulationPersistence adapter, migrazione e recovery |
| P0-009 | OPEN | Smoke Godot headless aggiunto | Esecuzione smoke, Windows/Android package e target-device evidence |

Il progetto usa asset generati proceduralmente e nessuna dipendenza o servizio a pagamento. Il waypoint NPC e il salvataggio locale sono scaffolding, non la simulazione autorevole. Le etichette IMPLEMENTED/PARTIAL descrivono codice presente, non test superati né una vertical slice verificata.
