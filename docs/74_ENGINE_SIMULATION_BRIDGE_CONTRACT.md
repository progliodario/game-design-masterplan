# Engine simulation bridge contract / Contratto del bridge di simulazione

**Status:** Python reference façade v1.14/API revision 14 IMPLEMENTED; Windows loopback sidecar + Godot client and Windows packaged sidecar lifecycle have passed earlier exact-SHA smoke. The Godot host/player integration remains partial. Godot workflow #76 is queued on HEAD `007e61b6e6f5535bc59a3b229a67ab6ff7b8d391`; Linux gameplay smoke, Windows export and Android APK results are pending. Android embedded runtime workflow #31 is in progress on the same SHA, following workflow #30's Maven Central HTTP 429 dependency failure (`jsr305:3.0.2`). The player is not yet a kernel Person and Android device/runtime acceptance is OPEN.
**Scope:** an engine-neutral command/read/persistence boundary over the Python reference kernel, with concrete Godot desktop and Android host adapters in development. It is not a completed player integration, vertical slice or final engine qualification.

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

SaveStore remains the only reference-prototype slot/envelope implementation. Its checksums, generation selection, backup recovery, locking and migrations must not be bypassed by an engine adapter. Snapshot schema v28 belongs to kernel persistence; bridge contract version 1 and API revision 12 are separate interface identifiers.

At the v1.2 milestone, the façade exposed five allowlisted gameplay commands and detached person/nearby read models, but no save, load or slot-enumeration operations. Reference v1.3 subsequently added the kernel-owned SimulationPersistence port described below. The host must continue to use that port rather than serialize actor state into a competing save format. A persisted host cursor is not needed to preserve simulation correctness; after load, consumers can re-read the event log or rebuild presentation from a snapshot.

## 7. Explicit non-goals / Cosa non fa

- No Unreal/Godot selection, engine project, plugin, C++ binding or packaged build.
- No player controller, camera, physics, animation, audio, UI or renderer integration.
- No arbitrary domain mutation API: the current API revision 13 exposes ten validated commands and one read-only shop-catalog method (`interact`, `travel`, `social_interaction`, `share_memory`, `observe_event`, `infer_memory`, `contest_memory`, `purchase_product`, `consume_product`, `share_memory_many` and the read-only `read_shop_catalog` method). The kernel retains authority over inventory, money, schedules, relationships and all domain preconditions.
- No new time-scale, pause, autosave or creative gameplay decision.
- No Windows/Android performance, memory, thermal or compatibility claim.
- No claim that the playable vertical slice or production engine-to-simulation integration is complete.

## 8. Acceptance and regression coverage / Accettazione e test

The reference tests verify contract versioning, constructor validation, authoritative clock reads, strict whole-minute inputs, exact advancement receipts, zero-minute no-op behaviour, bounded event pagination, cursor validation, gap detection, detached event payloads and snapshots, cursor continuity after restore, serialized concurrent advancement, validated allowlisted commands, idempotent retry receipts, detached person/nearby reads, access-aware interaction options and stable pagination cursors. The complete reference suite, repository integrity validator and deterministic district smoke test remain mandatory.

A production adapter is a separate task and must additionally prove:
1. equivalent command ordering on its simulation executor;
2. no live kernel-model references crossing into render/UI code;
3. stable entity identity across actor unload/reload and snapshot rebuild;
4. correct event consumption under pause, backlog and scene transitions;
5. save/load through the kernel persistence service;
6. a reproducible Windows and Android packaged vertical slice under the benchmark plan in [document 73](73_ENGINE_BENCHMARK_EXECUTION_PLAN.md).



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

The v1.3 kernel-owned persistence port detailed in §12 is implemented in the Python reference. The production engine adapter, packaged host and platform storage qualification remain open and owner/benchmark-gated.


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


## 24. Godot production host bootstrap and Windows development export (DEC-047)

The production host lives under `production/godot/`. Its player, camera, environment, presentation actors, HUD and reusable contextual interactions are Godot-side systems. The compact home exposes an interactive door, sofa, kitchen counter and bed. The Python reference kernel remains authoritative for simulation-domain state, event semantics, time, commands and SaveStore persistence. The current NPC waypoint routine and local JSON save file are explicitly temporary prototype behaviours; they are not the integrated SimulationBridge or kernel persistence adapter.

The Windows Desktop x86_64 debug preset and GitHub Actions export workflow are verified on exact source SHA `9733c46f1e31bf22674be999f2b59bb28d304d62`: Godot 4.8 imports the project, passes gameplay/save-load/SimulationBridge smoke on Linux and Windows, exports `LIFE_SIMULATION_WORLD.exe`, starts the exported executable headlessly, writes BUILD-INFO with SHA-256 and uploads a 34,847,797-byte ZIP artifact (artifact ID `17765514888`). This is an unsigned development build; no manual GUI play, install/upgrade, Android package/device, physical performance or thermal qualification is claimed.

Next adapter work must expose bounded clock/person/nearby/activity reads and dispatch validated bridge commands through an explicit local transport boundary. Engine nodes must retain stable domain IDs separately from temporary actor instances; the renderer must not advance authoritative time or synthesize domain outcomes. Save/load must move to the kernel-owned `SimulationPersistence` port rather than extending the prototype JSON file. The next implementation should prototype a local Windows sidecar using the existing Python kernel and standard-library transport, with explicit lifecycle, version handshake, message size limits, timeouts, detached JSON DTOs, command idempotency and fail-closed error handling; Android transport remains a separate packaging/architecture task.


## 25. First local sidecar transport prototype

A first transport implementation lives at `production/godot/tools/simulation_sidecar.py`. It binds only to IPv4 loopback (`127.0.0.1`), requires a per-session token compared in constant time, accepts bounded UTF-8 JSON-lines requests (256 KiB) and returns bounded JSON responses (4 MiB). Each request carries an ID, method, params and token. The `hello` handshake reports protocol version 1, SimulationBridge contract version 1, API revision 13 and snapshot schema v28.

The allowlist exposes clock read/whole-minute advancement, bounded event pages, detached snapshot/person/nearby/activity/memory reads, validated idempotent command dispatch, and slot save/load/list/delete/autosave through `SimulationPersistence`. Calls are serialized by the host adapter; the bridge remains the kernel's own serialized boundary and SaveStore remains the only persistence implementation. Errors are returned as typed transport/domain failures without leaking tracebacks. The server refuses non-loopback bind addresses and non-loopback peers.

Nine focused protocol regressions cover handshake, token rejection, whole-minute clock advancement, bounded nearby reads, idempotent command receipts, kernel-owned save/load, loopback-only bind enforcement, invalid-JSON recovery and request-size rejection. All nine passed in fast targeted validation #60 on Ubuntu and Windows (510 kernel tests per OS). The Godot `StreamPeerTCP` client now connects to the sidecar and has passed an end-to-end smoke on Linux and Windows: version/token handshake, clock read/advance, nearby read, kernel-owned SaveStore round-trip and idempotent command receipt. The CI workflow starts the sidecar externally for this test. The packaged game still does not bundle an embeddable Python runtime, automatically launch/monitor/restart/shutdown the sidecar, or bind NPC gameplay to kernel read models. Android transport remains a separate architecture/package gate. The Windows follow-up is now verified on exact SHA `bedc1ad5a2fd498726004b117f0955527f3265d9`: the exported game bundles official CPython 3.14.11 embeddable runtime (SHA-256 `516a66eb4ac3e0ae7d3ec16ae637f7857b4e7e50bfd7655a66a3c483cfbc8c47`), reference package and sidecar, launches it, validates ready-file/token handshake and gracefully shuts it down. Workflow #18 uploaded a 47,991,110-byte ZIP artifact (ID `17766333255`). Ongoing health monitoring/restart is not implemented. Next, bind NPC/gameplay to kernel read models and replace the local JSON prototype save with SaveStore. Do not start a parallel authoritative simulation clock or duplicate domain rules in GDScript.


## 26. Android embedded-kernel host architecture (DEC-048)

### Decision and boundary

Android must run the same authoritative Python kernel as Windows, but it must not assume a desktop process model. The current Android APK is a valid Godot arm64 debug export and remains explicitly **offline** until this section is implemented. Do not launch `python.exe`, use Termux/Pydroid as an external prerequisite, contact a remote simulation server, or duplicate kernel domain rules in GDScript.

The selected zero-cost architecture is embedded CPython 3.13 inside the Godot Android application:

- Godot 4.8 Android plugin v2 packages a Gradle/AAR library and its native dependencies.
- A GDExtension C++ host owns one embedded CPython interpreter and one serialized worker.
- CPython's Android arm64 `libpython`, required native standard-library modules, standard library and the existing `lifesim` source package ship inside the APK.
- Runtime assets are extracted atomically into the application's private data directory; no shared/external storage permission is required.
- The worker initializes CPython once, imports `SimulationBridge` and `SimulationPersistence`, and owns all Python object references and the GIL.
- GDScript submits only bounded, versioned requests. Responses are detached JSON-compatible values/signals; Python pointers never cross into the scene tree, renderer or UI.
- The allowlist and semantics remain identical to desktop protocol v1 / contract v1 / API revision 13. The transport is in-process, not TCP, but request IDs, serialized ordering, size limits, timeouts, error codes and idempotent command receipts remain equivalent.
- SaveStore remains the sole save-envelope, checksum, recovery and migration implementation. Its files live in the app-private data directory.

### Native and scripting boundary

Implement an `AndroidKernelHost` GDExtension class with:

1. `start(runtime_path, data_path)`: validate bundled runtime manifest/hash, extract versioned assets safely, initialize CPython in isolated mode and import the kernel.
2. `submit(request_id, method, params_json)`: reject unknown methods, invalid IDs, malformed JSON, requests above 256 KiB and queue depth above 64; enqueue without blocking the main thread.
3. A single worker thread that owns the Python interpreter and processes one request at a time. Use explicit GIL ownership and never execute arbitrary Python source.
4. A response signal carrying request ID, success/error and detached JSON. Cap encoded responses at 4 MiB.
5. `shutdown()`: stop accepting work, drain or cancel queued work deterministically, release Python references and finalize the interpreter only when safe. If interpreter finalization proves unsafe on Android, keep the interpreter alive until process exit and document that lifecycle choice rather than risking a native crash.

GDScript should expose the same async `request(method, params)` surface currently used by `simulation_bridge_client.gd`; Windows continues using the packaged loopback sidecar. Select the backend by platform without changing gameplay callers.

### Build and acceptance gates

1. Pin CPython 3.13 source/toolchain and NDK revision; build arm64 shared runtime and only the native modules required by the kernel/SaveStore.
2. Build the GDExtension against Godot 4.8-compatible `godot-cpp`; package it and CPython libraries in a plugin-v2 AAR. Enable Gradle Android export only for this preset.
3. Add a manifest of runtime file names, versions and SHA-256 digests; verify before extraction and never overwrite unrelated user data.
4. CI must inspect the APK for the plugin classes, GDExtension library, `libpython`, standard library payload and required Python extension modules. Validate ABI dependencies with NDK tooling.
5. Runtime smoke must prove interpreter initialization, kernel import, API revision handshake, read_clock, read_person, read_nearby, validated dispatch/idempotent receipt, SaveStore save/list/load, app pause/resume and clean shutdown or documented process-lifetime retention.
6. Only after a successful emulator/device smoke may Android be marked kernel-connected. Physical performance, thermal and memory qualification remain separate gates.

### Alternatives rejected

- Desktop subprocess sidecar: no bundled executable process model on Android and not equivalent to Windows `OS.create_process`.
- External Python app or Termux: breaks standalone distribution and adds user setup.
- Remote kernel service: violates offline-first single-player architecture and introduces network/service/privacy/availability dependencies.
- GDScript reimplementation: duplicates authoritative domain rules and risks behavioral drift.
- Paid embedding SDK: prohibited by the zero-spend policy.

### Evidence and limitations

The official Python Android guide describes embedded mode with `libpython`, standard-library and application assets, private extraction and the embedding API. Godot's v2 Android plugin system supports native libraries and GDExtension through Gradle/AAR packaging. These documents establish a supported architectural route, **not** a successful build or runtime proof for this project. The Android transport remains OPEN until the acceptance gates above pass.


### Native CPython arm64 build proof — 2026-12-24

Workflow #3 [Android embedded CPython runtime build](https://github.com/progliodario/game-design-masterplan/actions/runs/51648689334) passed on source SHA `ce2a8aa65007f414a46d6fceb48a08160db4a11b`. Artifact `17794011132` (80,461,617 bytes) contains CPython 3.13.18 built for `aarch64-linux-android` with NDK 27.3.13750724/API 21. Independent artifact inspection verified:

- `libpython3.13.so` is ELF64/AArch64 and targets Android 21; its dynamic dependencies are Android system libraries.
- `Python.h` and the Python 3.13 standard library are present.
- `fcntl`, `_hashlib`, `_ssl` and `zlib` extension modules are present.
- Bundled native libraries and the SHA-256 inventory verify.

This proves only native CPython build/package layout. The GDExtension, Gradle AAR, in-process interpreter initialization, bridge acceptance and physical-device runtime remain OPEN.


### Godot Android plugin v2 Kotlin/JNI implementation — 2026-12-24

DEC-049 selects a Godot Android plugin v2 Kotlin singleton plus JNI host for the in-process CPython runtime (no GDExtension and no local TCP listener). GDScript calls only `initializeRuntime()`, `request(method, paramsJson)` and `shutdownRuntime()`. Kotlin creates a per-process random session token, extracts the versioned CPython stdlib and exact `simulation_host.py`/`lifesim` sources into app-private storage, and invokes native initialization. JNI configures isolated CPython 3.13, imports the shared `BridgeApplication(..., transport="in-process")`, and serializes allowlisted detached JSON requests under the GIL/native mutex. The first implementation uses bounded synchronous calls; frame-time qualification on device must determine whether a background request worker is required.

The first debug AAR build passed in Android workflow #6 on source SHA `cd480f8957314c052427eaf13104e28415a1f91d`, artifact `17801079771` (23,981,185 bytes), SHA-256 `2165a58e471dc50f541b9ccbb53e1ef20c625b1cb2c7f934cfa369804741f513`. Independent ZIP/ELF inspection verified `libpython3.13.so` and `liblifesim_android.so` as ELF64/AArch64, JNI dependency on libpython, Android plugin v2 manifest metadata, CPython standard library, fcntl/_hashlib/_ssl/zlib extension modules, and the shared dispatcher/kernel source. This is native build and AAR package evidence only; it is not proof of interpreter initialization inside the exported APK. The next gate builds debug and release AARs on the same commit, includes them in the Android APK, and verifies the APK package contents; emulator/physical-device handshake, clock, social-command and SaveStore acceptance remain mandatory.


## 27. Current production integration status / Stato dell'integrazione

The production game now has a Godot 4.8 project, a GDScript client, a shared transport-neutral `BridgeApplication`, a Windows loopback sidecar path and an Android plugin-v2 Kotlin/JNI CPython 3.13 path. The Windows packaged host has previously verified process startup, authenticated ready handshake, bridge calls and shutdown. The Android CPython runtime/plugin and same-commit integrated APK packaging have passed CI build jobs; this is packaging evidence, not proof of a complete on-device session.

The production NPC Luca is attached to a kernel person/read model and follows the kernel schedule/route graph and `active_journey`; a subset of social commands is dispatched as `resident-ada` in the reference world. The currently controlled Godot protagonist is **not yet** a kernel Person. Player needs, wallet and timed work reward remain host-side prototype data. The game save stores the kernel world through `SimulationPersistence` but some player presentation state remains in a separate host save. These boundaries must be unified before the vertical-slice integration gate.

The latest previous Godot workflow (#57, source SHA `697df2c100f499829cbf6a15fa2368329a18162c`) had Linux and Windows gameplay smoke failures caused by an incorrectly unindented call in `main.gd::_build_house()`; the same workflow's Android APK job passed and CPython runtime workflow #29 passed. The indentation correction is in the subsequent repository batch, but the result is not VERIFIED until a new exact-SHA import/smoke/export run passes.

The owner-provided Android screenshot showing `Kernel CPython Android collegato.` is session-specific partial runtime evidence without an APK SHA or full acceptance record. Physical device tests must still cover singleton registration, CPython startup, handshake, clock/person/social/SaveStore, touch, pause/resume and process recreation. No FPS/thermal claim is made.


## 28. Player identity and coarse presence registration

The production SimulationBridge host seeds a separate stable protagonist identity (`player-protagonist`) and backfills it once when loading legacy world slots that predate the player Person. Existing saved protagonist data is never replaced. The Godot host maps the player transform to the nearest known route-node anchor in the starter district and dispatches the idempotent `register_presence` command only when the coarse location changes.

`register_presence` requires an existing person, a known route-node ID and no active kernel journey. It updates `Person.location_id` through a World domain method and emits `person.location_changed`; repeated reports for the same location are no-ops, while the bridge command receipt remains idempotent across retries and restored snapshots. The player-to-NPC in-person social command first synchronizes the actual player actor position, then relies on the kernel's existing same-location precondition. This is a coarse district-zone mapping, not continuous world-coordinate simulation, pathfinding or proof of sensory perception. The anchor map/range remains an engine presentation adapter and must evolve with the district's navigable regions.


## 29. Player needs activity commands

The player uses the kernel's existing need fields and Person.energy projection. The idempotent adjust_needs command accepts a non-empty map of known need IDs to signed integer deltas, applies all validation before mutating, clamps each result to 0–100, emits needs.changed only for actual changes, and keeps Person.energy = 100 - Person.needs[energy]. Command IDs and receipts make retries replay-safe.

The production Godot host reads read_person to render the player's money and need/energy state in the HUD. Connected-world sleep, shower and relax actions dispatch adjust_needs deltas; the kernel's hourly world advance remains the only connected-time needs decay. Paid meals remain unavailable in connected mode until purchase and wallet are wired to the authoritative ledger. Work shifts remain unavailable until the player is connected to Job/WorkTask and exactly-once payroll. The older host-side needs/work implementation remains only as an offline fallback and is not authoritative when the sidecar is connected.
