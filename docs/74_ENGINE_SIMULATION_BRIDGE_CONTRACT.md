# Engine simulation bridge contract / Contratto del bridge di simulazione

**Current status — 2026-12-28:** Python reference façade and production BridgeApplication are implemented at SimulationBridge contract v1 / API revision 19. API18 multi-container storage is verified; API19 now exposes kernel-owned timed player activities (start, duration, completion, product consumption and need relief), with the world clock advanced in serialized chunks. Full matrix #710 (593 tests), Fast #329 and CodeQL #762 passed on exact SHA `f5c9ad4711e7843eb3a6d3e8e4fdf3749f344d0d`. Godot #192 on exact SHA `0b0f33367bee8c528e5e98bc68e606311b9832c0` passed Linux headless contextual activity-planner smoke, Windows packaged export and Android arm64 APK export. CPython AAR #150 passed on the same SHA and was consumed by the APK. Physical-device acceptance remains open.

**Scope:** this document defines the engine-neutral command/read/persistence boundary and its production Godot desktop/Android adapters. API18 multi-container storage and clock/HUD synchronization now work in the headless gameplay smoke. The complete vertical slice, generalized contextual dialogue, expanded storage lifecycle, crash/power-loss recovery qualification, physical device acceptance, performance and release 1.0 remain open. AAR/APK export is not physical-device runtime acceptance.
## 1. Purpose and decision boundary / Scopo e perimetro decisionale

The reference kernel already owns the authoritative world clock, entities, domain rules, event history and versioned snapshots. A future 3D host needs a narrow interface that does not make engine objects authoritative or couple simulation rules to a particular engine.

Il bridge definisce il confine neutrale rispetto al motore. DEC-047 ha selezionato provvisoriamente Godot 4.8 per il primo host di produzione, in base alla delega DEC-038. La scelta resta reversibile; benchmark e qualifica fisica sono ancora OPEN, ma non bloccano più il bootstrap.

## 2. State ownership / Proprietà dello stato

| Concern | Owner | Rule |
|---|---|---|
| World clock and simulation-time advancement | Reference kernel | The kernel alone advances authoritative world time and runs due simulation systems. |
| People, buildings, economy, relationships, transport and other domain state | Reference kernel | Stable domain IDs identify entities; engine actor IDs are temporary presentation handles. |
| Causal event history and domain outcomes | Reference kernel | Events describe state changes; the host consumes copies and must not invent authoritative outcomes. |
| Save schema, migration, checksums and slot recovery | Kernel and SaveStore | The host must not parse, rewrite or bypass the save envelope. |
| Input capture, rendering, animation, audio, UI and interpolation | Future engine host | These are presentation/input concerns and do not become authoritative simulation data. |
| Transient visual effects and frame-local state | Future engine host | They may be reconstructed from snapshots/events and can be discarded/rebuilt. |

The rule is one-way: the host requests bounded simulation operations and observes detached results. The kernel must not depend on engine headers, actor lifetimes, renderer state, UI objects or frame callbacks.

## 3. Contract v1 / Interfaccia v1

The Python reference implementation is `prototype/reference_sim/src/lifesim/engine_bridge.py`. Public types are re-exported from `lifesim`.

### Version and operations

- `SimulationBridge(world: World)` accepts one existing kernel World. `CONTRACT_VERSION = 1` identifies this host contract; it is independent of the current world snapshot schema (v28).
- `read_clock() -> str` returns the authoritative world timestamp in ISO 8601 form, preserving its stored timezone offset.
- `advance_world(minutes: int) -> AdvanceReceipt` accepts a non-negative integer number of simulation minutes (booleans and fractional values are rejected). It delegates to `World.advance`, not to renderer frame time.
- `read_events(after_sequence=0, limit=128) -> EventPage` returns at most 4096 detached events after a one-based sequence cursor. Sequence zero means no events have been consumed. The returned `next_sequence` is the last event consumed; supply it on the next call. A future cursor is rejected.
- `read_snapshot() -> dict` returns a detached, JSON-compatible copy of the current kernel snapshot. Use it for controlled bootstrap, diagnostics or rebuilding presentation state, not for per-frame polling.

### Data transfer objects

- `AdvanceReceipt`: start/end timestamps, requested whole minutes, first/last emitted event sequence (or null when no event was emitted), and emitted event count.
- `BridgeEvent`: sequence, stable event ID, kind, timestamp, cause, participant IDs and a deep-copied payload.
- `EventPage`: tuple of detached events, continuation cursor and a flag indicating whether more events are available.

Current event IDs use the kernel's `evt-NNNNNN` format. The bridge verifies that IDs in a returned page match the contiguous event-log sequence. The event log is currently append-only and included in world snapshots; cursors are observation progress, not domain state or a separate save record. Presentation consumers should use event IDs to avoid replaying the same one-shot effect after a rebuild.

The DTO dataclasses are frozen, and mutable payload dictionaries are deep-copied. Mutating a received payload or snapshot cannot mutate the authoritative world. The Python boundary is an API discipline, not a security sandbox: once a host gives a World to the bridge, it must stop using the original reference for direct mutation.

## 4. Time and frame-rate separation / Separazione tra tempo e frame

The world clock is authoritative and advances only in integer-minute steps through the bridge. The host must never pass render-frame delta, wall-clock time or a floating-point duration directly to the kernel.

A future host loop may accumulate elapsed frame time and convert it into whole simulation minutes according to the game's chosen time scale. It must preserve fractional remainder and any intentional backlog rather than silently dropping time. The project has not selected a default real-time-to-world-time ratio, pause policy or time-scale UX; those remain gameplay/design decisions, not assumptions embedded in this bridge.

The kernel's `advance` method remains responsible for schedules, needs, journeys, weather transitions, settlements and other due systems. A host should not reimplement those rules in its tick loop.

## 5. Threading and lifecycle / Threading e ciclo di vita

Every public bridge operation is serialized with an internal re-entrant lock. The integration contract assumes a single logical simulation writer: after ownership is handed to the bridge, all world mutation goes through that bridge (or a future command port on the same simulation executor). The lock cannot protect against code that bypasses the bridge and mutates the original World directly.

Rendering and UI threads should consume detached DTOs/snapshots and enqueue future commands; they must not retain live Person, Building, Event or other kernel model objects. A production C++/engine adapter will need an explicit queue/executor implementation with equivalent ordering and back-pressure rules.

## 6. Persistence boundary / Confine della persistenza

SaveStore remains the only save-envelope, checksum, generation, backup/recovery, locking and migration implementation. The kernel-owned SimulationPersistence service exposes save/load/list/delete/autosave through the bridge; the host must not parse, rewrite or bypass the envelope.

The current kernel snapshot schema is v28; the host contract version remains 1, while the implementation handshake/API revision is **16**. Keep these identifiers distinct. API revision describes the allowlisted host façade; snapshot schema describes durable kernel state; transport protocol version describes the wire format.

The Godot host saves the kernel world and detached presentation state through SimulationPersistence/SaveStore. SaveStore envelope v2 groups kernel world and protagonist presentation transform (position/yaw/door) in a checksummed record and migrates legacy host v1 data. Fault injection, crash/power-loss recovery qualification, full appearance/object-transform persistence and physical storage lifecycle remain open. No second host-owned domain save format may be introduced.

A read/write command must be idempotent where retry is possible. The kernel event log records command receipts; restored snapshots rebuild the receipt cache. After load, the host re-reads person/storage/read models rather than assuming old UI state is authoritative.

## 7. Explicit non-goals / Cosa non fa

- No arbitrary domain mutation API: the host may invoke only the methods advertised by the versioned handshake and the validated command allowlist. It must not bypass domain preconditions or directly mutate kernel models.
- No domain rules duplicated in GDScript: needs decay, money, payroll, stock, inventory, relationships, presence, NPC schedule and causal events remain kernel-authoritative.
- No claim that the current playable prototype is a complete vertical slice, region-scale world or release candidate.
- No claim of physical Windows GUI acceptance, Android device/emulator acceptance, install/upgrade acceptance or sustained performance/thermal/battery qualification without named hardware and exact build evidence.
- No inference that reference-kernel tests alone prove Godot UI correctness or a packaged host runtime.
- Multiplayer, network-hosted simulation and mandatory paid services are outside the current offline single-player 1.0 architecture.

## 8. Acceptance and regression coverage / Accettazione e test

Reference tests verify contract versioning, constructor validation, authoritative clock reads, strict whole-minute inputs, exact advancement receipts, zero-minute no-op behaviour, bounded event pagination, cursor validation/gap detection, detached payloads/snapshots, cursor continuity after restore, serialized concurrent advancement, validated allowlisted commands, idempotent retry receipts, detached person/nearby reads, access-aware interaction options and stable pagination cursors. The full reference matrix, repository integrity validator and deterministic district smoke protect the kernel/repository layer.

Production acceptance is separate:
1. Godot headless import/gameplay/save-load/bridge smoke on the exact gameplay SHA.
2. Windows x86_64 packaged export with CPython/sidecar launch, authenticated handshake, request flow and clean shutdown/restart.
3. Android arm64 AAR build, APK integration and package inspection on a shared SHA.
4. Physical Android device/emulator runtime: plugin registration, CPython initialization, bridge handshake, clock/person/social/SaveStore calls, touch, pause/resume and process recreation.
5. Windows GUI playtest on a named PC and ordinary player journey without developer tools.
6. Storage fault-injection/recovery and platform lifecycle tests.
7. Performance/soak with frame-time p50/p95/p99, spikes, CPU/GPU, RAM/VRAM, load/stream, thermals and battery on named hardware.

Godot #163 and CPython Android #118 passed the first three build/smoke/packaging scopes on gameplay SHA 0c392a0e78bcbdd23e2452947acbc1ed5952adb7. They do not prove the remaining device, GUI, storage, slice or performance acceptance.

## 9. Host command port and compact person reads / Porta comandi e letture compatte

Contract v1.1 adds a deliberately small command allowlist that reuses existing kernel actions without duplicating domain rules:

| Command | Target | Arguments | Kernel operation |
|---|---|---|---|
| `interact` | interactable ID | `verb` | `World.interact` |
| `travel` | destination node ID | optional `mode` (default `walk`) | `World.travel` |
| `social_interaction` | person ID | `action_id`, optional `channel` | `World.social_interaction` |
| `purchase_product` | business ID | `product_id`, optional positive `quantity` | `World.sell_product` |
| `consume_product` | product ID | optional positive `quantity` | `World.consume_product` |

`dispatch_command(command_id, actor_id, action, target_id, arguments)` validates a stable 1–128 character command ID and JSON-compatible argument object. Unknown/extra/missing arguments and kernel precondition failures are recorded as rejected command results. A domain denial (such as a private door remaining closed, or a social request not being accepted) is a completed command with a negative outcome, not a transport/validation failure.

Every command ID is bound to a SHA-256 fingerprint of the actor, action, target and normalized arguments. The kernel event log records the receipt in `bridge.command_recorded`; on bridge construction the cache is restored from that log. Retrying the same ID and exact request returns the prior receipt without repeating side effects, including after `World.to_json()/from_json()`. Reusing an ID for a different request is rejected. Rejected attempts are also idempotent: use a new ID after preconditions change.

The receipt distinguishes processing status (`completed` or `rejected`) from the action's domain `success` and includes the domain event sequence range. The bridge's command-record event follows the domain events and is itself visible to event consumers. Command IDs must be unique for a world save; hosts should create one per intentional player action and retain it across transport retries.

`read_shop_catalog(actor_id, business_id)` returns a detached catalog for the selected business: active/open state, actor location, product identity/category/unit, unit price, stock quantity, weight and need relief. It is read-only; `purchase_product` remains the only sale path and the kernel enforces opening hours, stock, funds and carry capacity. `consume_product` applies product need relief and inventory removal exactly once through the command receipt. Player employment is also command-authoritative: accept_job, create_work_task, start_work_task, advance_work_task, pause_work_task, resume_work_task, submit_work_task and complete_work_task are allowlisted, idempotent and actor-owned. read_person returns compact active-task summaries; payment uses the existing ledger and the kernel's completed-task guard returns the original transaction on repeated completion.\n\n`read_person(person_id)` returns a compact detached read model with location, balance, needs, inventory, capacity, active activity/journey and stable identity. It intentionally omits the complete persistent profile and is suitable for targeted UI refreshes rather than full snapshot polling.

This is still a reference Python contract. The cache is durable only because command receipts are appended to the world's existing event log and world snapshots include that log. A production engine adapter must preserve the same event-log/save contract. Save-slot operations remain owned by `SaveStore`; v1.1 does not add engine-side save/load or expose live mutable domain entities.



## 10. Nearby entity and interaction-option read model / Entità vicine e opzioni

`read_nearby(actor_id, location_id, after_cursor=None, limit=64)` returns a deterministic, bounded page of people and interactables sharing the same route-node location. "Nearby" in this reference contract means co-located at the same route node; it does not claim geometric radius, line-of-sight or collision queries.

Each entity is a detached JSON-compatible dictionary with stable ID and type. Person entries expose only name and life stage. Interactable entries expose name, target type and available verbs. Public objects expose the six verbs currently accepted by `World.interact`; private/restricted objects expose no verbs unless the actor is the owner or has explicit permission. The read does not mutate world time or emit events.

Entities are sorted by stable typed key (`interactable:<id>`, then `person:<id>`). Pass `next_cursor` unchanged to continue. A cursor absent from the current location is rejected as unknown/stale rather than silently skipping entities. Limits are 1–256. The host should refresh from the first page if location membership changes during pagination.

## 11. Persistence port milestone

The v1.3 kernel-owned persistence port is implemented in the Python reference and is used by the production Godot host. Save/load/list/delete/autosave are dispatched through the shared BridgeApplication; the host never manipulates the SaveStore envelope directly. Packaging and CI smoke are established, while physical storage lifecycle and crash/power-loss recovery remain separate open gates. This is an implemented host integration, not an owner- or benchmark-approval gate.

## 12. Kernel-owned persistence service / Servizio di persistenza del kernel

Reference v1.3 adds `lifesim.persistence.SimulationPersistence`, re-exported from `lifesim`. It accepts an existing `SaveStore` and exposes only engine-neutral slot operations:

- `save_slot(slot_id, bridge) -> dict`: takes a detached snapshot through `SimulationBridge.read_snapshot()`, reconstructs a validated detached `World`, then delegates envelope creation, generation selection, checksum, backup and locking to `SaveStore.save_slot`.
- `load_slot(slot_id) -> SimulationBridge`: delegates validation, migrations and backup recovery to `SaveStore.load_slot`, then wraps the restored world in a fresh bridge. Persisted command receipts remain in the world event log and rebuild the bridge idempotency cache.
- `list_slots() -> list[dict]` and `delete_slot(slot_id) -> bool`: delegate slot discovery and deletion to SaveStore; returned metadata is detached.
- `autosave(bridge, keep=3) -> dict`: captures a detached bridge snapshot and delegates rotation and writing to SaveStore.
- `last_recovery`: exposes whether the most recent load used the primary or backup.

The service never accepts engine actor state, filesystem paths or raw save-envelope data from a host. It does not duplicate checksum, format-version, recovery, migration, atomic-write or cross-process locking logic. A host must provide the SaveStore instance during composition; the location and lifecycle of its storage root remain host-configuration concerns, not a second persistence implementation.

The port guarantees a consistent point-in-time bridge snapshot under the bridge's own lock. SaveStore then serializes file operations under its directory lock. Concurrent domain mutation must still be routed through the bridge's single-writer contract; this service does not make direct World mutation safe.

## 13. v1.3 persistence acceptance / Accettazione persistenza v1.3

Regression coverage includes slot round-trip, restored command idempotency, missing-slot errors, detached slot metadata, delete semantics, autosave rotation, backup recovery, input type validation and save-after-load continuation. Existing SaveStore fault-injection, locking, checksum and migration tests remain the authority for file-level guarantees.


## 14. Explainable activity read model / Read model delle attività NPC

`read_activity_plan(person_id)` returns a detached JSON-compatible explanation from the kernel's deterministic need-based planner. It reports whether the person is blocked, the six ordered activity candidates, each candidate's availability reason and the selected action. It is read-only: it does not start an activity, consume a product, advance time or append an event. Unknown/blank person IDs are rejected. The bridge serializes this read under its own lock, and returned nested data is detached from authoritative world state.

This read model is intended for future host diagnostics and developer inspection. It does not expose a mutable planner object, create persistent memories, or replace gameplay commands. The underlying explanation is transient and recomputed from current world state on each read.


## 15. Event-backed NPC memory read model — reference v1.5

`read_memories(person_id, limit=64)` returns up to 256 most recent event references already associated with that person by the kernel's existing event emission path. Records contain event sequence, identity, timestamp, kind, cause, participants and a detached payload. The adapter labels provenance as `participant_event` only. It does not claim that participation means perception or understanding, and it does not invent confidence, emotional salience or decay. `confidence` is therefore null and `retention` is `event_log_lifetime` until a separately designed knowledge model is implemented. Unknown persons, malformed limits and dangling event references are rejected. Reads are locked, read-only and detached; no schema migration is required.


## 16. Explicit in-person memory communication — reference v1.6

The allowlisted host command `share_memory` accepts a source event ID and a recipient person ID. The kernel requires two distinct people at the same non-null location, an event that exists in the authoritative log and is already present in the sender's memory references. The initial implementation deliberately supports only `in_person`; phone/online transfer and inferred rumours are not silently simulated. A successful transfer emits `npc.memory_shared` with sender/recipient, channel and a detached copy of the source event's causal metadata and payload. The new event is attached to both participants' event-backed memory references. The memory read model labels this event's provenance `communication`, while ordinary participant events remain `participant_event`. Confidence is still null: successful transfer does not prove that the recipient agrees with, believes or correctly interprets the information. Stable command IDs make retries idempotent, including after snapshot restore. No snapshot schema change is required.


## 17. Direct same-tick observation — reference v1.7

The allowlisted `observe_event` command records a narrow form of direct observation. The source event must exist, have at least one participant, have the exact current world timestamp, and not list the observer as a participant. The observer and every source participant must have the same non-null location at that tick. A successful call emits `npc.memory_observed` for the observer, with detached source-event metadata/payload and the explicit `co_located_same_tick` observation mode. The memory read model labels this record `observation`; ordinary participant-linked events remain `participant_event`, and communicated events remain `communication`. This is a conservative witness rule, not a general perception simulation: visual range, occlusion, hearing, attention, line of sight, sensory modality and comprehension are not inferred. A stale event cannot be retrospectively witnessed through this command. Stable command IDs make retries idempotent. No snapshot schema change is required.


## 18. Source evidence payload validation — reference hardening

Both `share_memory` and `observe_event` now pass source payloads through one JSON-detachment boundary. Non-serializable values, non-finite numbers and cyclic structures become a stable domain `ValueError` instead of leaking a raw JSON encoder exception through the bridge. The command port records the request as rejected and emits no partial memory-transfer or observation event. This is defensive validation of source evidence; the canonical event log remains unchanged, and the snapshot schema remains v28.


## 19. Bounded NPC memory pagination — reference v1.9

`read_memories(person_id, limit=64, before_sequence=None)` returns a bounded page of the person's event-backed memory evidence, newest page first. `before_sequence` is an exclusive event-log sequence cursor; the response includes `next_before_sequence` when older records remain. Pass that cursor to retrieve the next older page. The default call preserves the existing latest-record view. The bridge validates cursor types/range, validates all stored memory references (including references outside the returned page), and returns detached data under its lock. Pages are stable by event-log sequence, chronological within each page, and can be concatenated without gaps or duplicates when the log is append-only. A later append does not shift an existing exclusive cursor. The implementation retains at most `limit` detached page records while scanning the personal history, rather than materializing every historical DTO; the event-ID index still scales with the world event log and every reference is still checked. No event, memory reference or save schema is modified.


## 20. Sender-authored retelling variants — reference v1.11

The share_memory command accepts the existing required source_event_id and optional channel plus optional retelling object. A retelling object has exactly two keys: mode (paraphrase, summary or uncertain) and content (a JSON object up to 16 KiB UTF-8). The kernel stores the sender-authored account in retelling_history with reporter_id and the exact source_event_id it was based on. Existing history is inherited on a relay; a new account appends without replacing earlier entries. The original source payload remains independently detached and unchanged. Retelling history is capped at eight entries, aligned with the transmission-depth bound. Malformed input, invalid modes, non-JSON values, oversized content and malformed stored history are rejected before append. This is a provenance container for authored claims, not semantic transformation, belief, truth validation, source credibility or independent evidence. No snapshot schema change is required.


## 21. Bounded multi-recipient memory propagation — reference v1.12

The tenth idempotent command, `share_memory_many`, accepts `recipient_ids` (a list of two to eight distinct person IDs), required `source_event_id`, and optional `channel` and `retelling`; `target_id` must be null. The sender must own the source event, every recipient must be a different person at the sender's current location, and no recipient may already hold the source event. The kernel prevalidates the entire recipient set before appending any delivery event. A successful command emits one ordinary `npc.memory_shared` event per recipient, so each recipient gets its own event-backed memory reference and each branch can be relayed independently. The events share the same root source and authored retelling history, while later relays append their own immediate source-event IDs to separate lineages. The fan-out is capped at eight recipients and uses the existing command fingerprint/receipt mechanism for idempotent retries. Invalid recipient sets produce a rejected command receipt without partial delivery. This does not establish independent corroboration, count witnesses, infer belief or adjudicate truth; branches sharing a root remain one source lineage. No snapshot schema change is required.


## 22. Causal source-root projection — reference v1.13

The read_memories projection now resolves source-root event IDs through communication, observation, inference and contestation records. Every returned record exposes source_root_event_ids and distinct_source_root_count; convergent relay branches and repeated copies of one root collapse to one distinct root. Inference records union the roots of their cited events. Contested records additionally expose hypothesis_source_root_event_ids and counter_source_root_event_ids separately, so a caller can inspect which side each root supports without changing the unresolved status.

This is structural provenance reconciliation only. Distinct event roots are not proof of statistically or socially independent witnesses, and distinct_source_root_count is not a corroboration score, confidence value or truth verdict. Retelling text is not a source root. Unknown references, malformed source lists and cyclic evidence graphs are rejected by the read model. No event-log or save-schema migration is required; the DTO addition is backward-compatible for consumers that ignore unknown fields.


## 23. Iterative and memoized source-root resolution

The v1.13 memory read model resolves source roots with an explicit iterative depth-first traversal rather than Python call-stack recursion. A valid chain of inference/contestation references can be much deeper than the bounded eight-hop communication lineage, so recursion depth is not a safe proxy for evidence-graph depth. The traversal preserves the existing ordered, deduplicated root output and fail-closed handling of unknown, malformed, dangling and cyclic references. A per-read memo table reuses resolved roots when multiple memory records converge on the same evidence subgraph. The cache is request-local and is neither persisted nor exposed in the DTO; no event or save-schema format changes.


## 24. Godot production host bootstrap and Windows development export (DEC-047) — historical milestone

This section records the initial Godot/Windows bootstrap decision, not the current implementation state. The production project now lives under production/godot/. Godot owns scenes, rendering, input, camera, collision, animation, audio and UI, while the kernel owns authoritative simulation and persistence.

The original Windows x86_64 preset/export demonstrated that Godot 4.8 could import the project and package an executable. Those early artifacts and SHA values are historical evidence only. For the later integrated prototype, use the current evidence summary in §27 and the exact-SHA workflow records; do not treat early exports as current-build or platform acceptance.

The initial local sidecar direction was retained: bounded JSON, authenticated loopback transport, explicit lifecycle, version handshake, detached DTOs, command idempotency and fail-closed errors. It has since been integrated into the packaged Windows host.

## 25. Windows CPython sidecar — historical implementation milestone

The first Windows sidecar implementation lives at production/godot/tools/simulation_sidecar.py. It binds only to IPv4 loopback (127.0.0.1), authenticates a per-session token, accepts bounded UTF-8 JSON-lines requests (256 KiB) and returns bounded JSON responses (4 MiB). Each request carries an ID, method, params and token. It introduced protocol v1 / contract v1 and the versioned API handshake.

That initial milestone proved the transport protocol and local save/load/command path on Windows. The packaged host has since added automatic CPython sidecar startup, ready-file validation, shutdown/restart and NPC/player integration. The Android runtime uses in-process Kotlin/JNI rather than this TCP transport. The early artifact sizes, SHA values, workflow numbers and claims that runtime packaging was still absent are historical; see §27 for the current supported surface and exact-SHA evidence.

## 26. Android embedded-kernel host architecture (DEC-048) — selected architecture and historical milestones

Android runs the same authoritative Python kernel as Windows, without a desktop subprocess or remote simulation service. The selected zero-cost architecture embeds CPython 3.13 in the Godot Android application:

- Godot 4.8 Android plugin v2 packages a Gradle/AAR library and native dependencies.
- A Kotlin singleton plus JNI initializes isolated CPython 3.13 and imports the shared BridgeApplication(..., transport="in-process").
- Runtime assets are extracted into app-private storage; no shared/external storage permission is required.
- GDScript calls initializeRuntime(), request(method, paramsJson) and shutdownRuntime(); the bridge serializes bounded detached JSON requests under the GIL/native mutex.
- SaveStore remains the only save-envelope/checksum/recovery/migration implementation.
- No Termux/Pydroid prerequisite, remote kernel service or GDScript domain-rule reimplementation is permitted.

The first native CPython, AAR and plugin-v2 build milestones below are historical evidence of the architecture being assembled. The integrated AAR/APK packaging path has since passed CI on the later gameplay SHA recorded in §27. These milestones do not prove runtime acceptance on a physical Android device.

The Kotlin/JNI bridge currently uses bounded synchronous calls. Whether it needs a background request worker must be decided by frame-time and stall measurements on target devices, not by assumption. Any later change must preserve serialized ordering, request bounds, idempotency, private-data handling and clean process-lifetime behavior.

## 27. Current production integration status / Stato dell'integrazione

### Implemented host and transport

The production game contains a Godot 4.8 project, GDScript SimulationBridgeClient, a shared transport-neutral BridgeApplication, a Windows loopback CPython sidecar and an Android plugin-v2 Kotlin/JNI embedded CPython 3.13 path. The Windows host launches the packaged sidecar, validates an authenticated ready-file handshake, serializes requests, supports restart and shuts down the process. Android initializes the embedded runtime through the plugin singleton and uses the same method/contract/API handshake; its transport is in-process, not TCP.

The host advertises bridge contract version 1 and **API revision 19**; the kernel world snapshot schema is v28. The host RPC surface includes hello, clock read/advance, event pages, detached snapshot/person/nearby/social-context/shop/storage/activity/memory reads, validated command dispatch, SaveStore-backed save/load/list/delete/autosave and shutdown. Domain commands are allowlisted and idempotent where retries can occur.

### Authoritative protagonist and gameplay state

The player is a stable kernel Person with ID player-protagonist; host bootstrap seeds it once and legacy slot backfill preserves existing identity/state. The Godot host maps world position to validated route-node anchors and issues idempotent coarse register_presence updates when the zone changes. This is a coarse district-location adapter, not continuous world-coordinate pathfinding or full physical perception.

The kernel owns player needs, energy projection, wallet/ledger, Market stock/pricing/opening hours, purchases/consumption, employment/WorkTask lifecycle, payroll and inventory/storage. The current Godot-connected gameplay paths include:
- reading the player Person/read model into the HUD;
- needs/activity commands through allowlisted adjust_needs and kernel clock advancement;
- Market product purchase and consumption with authoritative stock/funds/carry checks;
- job acceptance, WorkTask creation/progression/pause/resume/submission and ledger-backed exactly-once payroll;
- personal inventory and location-scoped storage: accessible container discovery, home pantry, personal cupboard and Market locker; single/bulk store_product / take_product transfers with quantity/weight/capacity enforcement and current-building permission checks;
- meal consumption from carried food, falling back to available pantry stock;
- contextual player-to-Luca social dispatch with same-location precondition and kernel-owned outcome.

Offline local needs/work are fallback-only when the bridge is not connected; they are not a second authority in connected mode.

### NPC, social and memory integration

Luca is bound to the kernel person/read model, route graph and active_journey; its routine/summary is refreshed from kernel reads. The reference kernel supports deterministic social actions including greet, small talk, compliment, offer help, argue, apologize, ask a favor, invite and decline, with directional relationship consequences and memory/event provenance.

API revision 17 adds a detached read_social_context projection: directional relationship dimensions plus the nine supported social actions with availability, co-location and reciprocal-trust preconditions evaluated by the kernel. Godot now presents selectable Luca dialogue options, sends only the selected allowlisted command, explains kernel refusals and re-reads directional relationships after the outcome. The UI displays before/after changes from the read model; it does not calculate trust thresholds or relationship deltas. This is the first production dialogue-choice path, not yet a general conversation framework for every NPC. Broader NPC coverage, authored branching content and memory/knowledge-aware responses remain OPEN. Explicit intimacy/consent flows remain governed by the kernel's adult/consent checks and are not implied by relationship status.

### Persistence and qualification

SaveStore envelope v2 stores the kernel world and protagonist presentation transform (position/yaw/door) in a checksummed record; legacy host v1 migration exists. The host uses kernel-owned SimulationPersistence. Fault-injection across write/replace/backup, crash/power-loss recovery qualification, complete multi-slot/autosave lifecycle, and remaining appearance/object-transform persistence remain OPEN.

Godot workflow #171 on gameplay SHA `d2f050e1c9dde20b0f668fe6efdee0f1a5bc6852` passed Linux headless gameplay/save-load/SimulationBridge smoke (including API18 storage and clock/HUD synchronization) and Windows x86_64 packaged development export/sidecar acceptance. Its Android APK and matching CPython Android #127 AAR/runtime build also passed. Repository matrix #697 (591 tests), Fast #313 and CodeQL #746 passed on exact SHA `2a21e66d7c793db8eee61ce507d40676fe90a629`.

### Explicitly unverified

- Android runtime on named physical device/emulator, actual touch behavior, pause/resume, process death/restore, install/upgrade and visual rendering;
- Windows GUI playtest, install/upgrade and ordinary player-session acceptance;
- SaveStore crash/power-loss qualification on simulated failure matrix and physical storage lifecycle;
- frame-time p50/p95/p99 and worst spikes, CPU/GPU, RAM/VRAM, loading/streaming, Android sustained thermals and battery;
- complete vertical slice, regional map, NPC population continuity beyond starter anchors, full contextual dialogue/relationship UX, expanded storage lifecycle, full appearance persistence and release 1.0.

A previous Android horizontal-banding report remains undiagnosed until it can be reproduced with exact APK SHA, device/GPU/OS, scene/settings and logcat. AAR/APK export is not device runtime acceptance. A headless smoke is not human GUI acceptance. A reference-kernel test is not a packaged-gameplay test.


## 28. Player-selected social dialogue read model — API revision 17

The host allowlist exposes `read_social_context(actor_id, target_id, channel)`. The kernel evaluates available actions using the exact same `SOCIAL_ACTIONS` thresholds used by `World.social_interaction`; for in-person channels it marks every option unavailable when the two people are not co-located. The detached result includes stable actor/target identity, channel/co-location, current reciprocal trust, required trust and action availability/reason, plus six directional relationship dimensions (trust, respect, familiarity, affection, romance, rivalry) in both directions. Reading context is side-effect-free.

The player chooses an action from the Godot dialogue panel. Before dispatch, the host re-reads the context and checks that the selected action is still available; it then sends an idempotent `social_interaction` command. The kernel alone decides acceptance, applies directional consequences and records the causal event. The UI re-reads context afterward and compares the before/after DTOs. A refused request remains a completed domain outcome with `success=false` and a reason; the UI presents the real reason and unchanged/changed relationship values. Revalidation before command dispatch handles stale UI options; kernel command receipts remain the retry/idempotency authority.

## 29. Location-aware multi-container storage — API revision 18

The host allowlist exposes `read_accessible_storage_containers(actor_id)`. The kernel resolves the actor's current route node to its building and returns detached DTOs only for containers in that building which the actor may access. Each DTO includes stable container identity/name, building/owner/access metadata, item quantities and unit weights, stored weight and capacity. The projection is read-only and does not expose remote containers.

`read_storage_container`, `store_product` and `take_product` enforce both access permission and current-building presence in the kernel. API19 also exposes `start_activity` through the command allowlist; the host seeds the protagonist's home_id and the detached person read model returns it. A permitted owner cannot remotely inspect, deposit into or withdraw from a container in another building. The host starter world seeds the protagonist's pantry and personal cupboard at home plus a separate personal locker at the Market; entering another building refreshes the UI's accessible container list.

Godot's unified inventory panel exposes the carried bag and a selector for accessible containers, displays carried/stored weight and capacity, and offers single-unit and bulk deposit/withdraw actions. Pantry meals consume stored stock through the authoritative kernel. The UI refreshes the cached bag read model when changing containers so transfer buttons cannot target stale container IDs. This is the first working multi-container loop; more product categories, richer error presentation, full persistence/duplication recovery and broader housing access remain open.

API18 adds three kernel/bridge regressions for current-building transfer guards, accessible-container discovery and remote read rejection, plus one host transport regression. The current reference suite is 591 tests (526 kernel/bridge/domain, 43 SaveStore, 22 scenarios); matrix #697 passed all 591 across 10 jobs on exact SHA `2a21e66d7c793db8eee61ce507d40676fe90a629`. Godot #171 on gameplay SHA `d2f050e1c9dde20b0f668fe6efdee0f1a5bc6852` passed Linux headless storage, meal and clock/HUD smoke, Windows packaged export and Android arm64 APK; CPython Android #127 passed the matching AAR/runtime build.


## 30. Kernel-owned timed player activities — API revision 19

The command allowlist adds start_activity with a stable idempotency receipt. The validated payload carries activity_id, positive integer duration_minutes and optional need_relief, product_id and target_person_id; the command has no target_id. The bridge validates the argument shape and returns a detached activity DTO so later minute ticks cannot mutate a cached receipt. The kernel remains responsible for location, household, ownership, work-occupancy and product preconditions.

The protagonist is seeded with home_id through SimulationBridge.ensure_person, which registers building occupancy through World.assign_home; ensure_building_capacity grows the host-owned residence capacity before assignment, including after legacy slot restoration. Existing player records with a missing home are repaired idempotently. The detached read_person DTO exposes home_id. The kernel's hourly needs update recognizes an active sleep/rest activity, so sleep recovers energy while normal hunger, thirst and hygiene costs continue. An activity applies its need relief or consumes its product only when its duration completes during advance_world.

Godot uses kernel activities for shower (15 minutes), sleep (480 minutes), relax (30 minutes) and product consumption (20 minutes). Each action advances the authoritative world in chunks of at most 60 minutes; an action lock serializes this fast-forward against the normal one-minute/2-second world tick. The HUD clock, player needs/presence and NPC status are refreshed after completion. Work-task progress also consumes the matching 15 minutes of world time before the task advances. This is the first timed daily-life loop; work-shift autonomy, interruptions/cancellation UX, save/recovery during long activities and balancing still need expansion.

API19 adds two kernel/bridge regressions: timed activity completion with detached receipts/idempotent retry, and ensure_person home occupancy registration without mutating the seed; a host transport test covers player activity and home identity. The current source suite is 593 tests (528 kernel/bridge/domain, 43 SaveStore, 22 scenarios); the last verified full matrix #699 passed the previous 591-test inventory on exact SHA cf943b598222ebc06fc5a022373a013553ec13d4. The full 593-test inventory is verified by matrix #709; Godot #180 headless API19 smoke and Windows package are also verified. Android APK/AAR packaging remains in progress.
