# Reference Simulation Kernel

Engine-independent Python reference prototype for validating core simulation rules. It is not the playable game, has no graphics and does not select the final engine.

## Included systems
- Stable person, building, product, business and job identifiers, with age/life-stage progression, flexible directed family links, purchased goods carried in personal inventory, weight-based carry limits, person-to-person transfers and consumable effects on daily needs.
- World clock, daily schedule recurrence, hourly need updates, need-driven NPC activities (eat, drink, shower, sleep, rest and household socializing with explicit same-household/co-location validation), arrival-time-aware NPC commutes that reject overlapping personal activities or vehicle occupancy, with validated schedule schemas and strict clock inputs, and departure-time public-transit commutes that honor owner-bound fare passes without repeat charges.
- Hunger, thirst, hygiene, fatigue, stress and social-contact pressure.
- Home assignment with capacity and occupancy consistency, flexible households, shared finances, residential leases, deposits, monthly rent, arrears, landlord accounts, metered utility bills and appliance-driven electricity consumption.
- Business accounts, product catalogues, stock purchases, customer sales, opening hours, automatic reorder policies, paid supplier orders, scheduled deliveries, daily operating costs, insolvency recovery and business-funded payroll.
- Business service catalogues, prepaid bookings, FIFO queue dispatch, business/worker capacity limits, qualified worker assignment, material consumption, timed delivery, cancellation refunds and persistent service orders.
- Skill-gated hiring and structured work-task lifecycle (offer, acceptance, preparation, active work, pause/resume, submission, approval, failure/cancellation, exactly-once payment and skill growth).
- Directed relationship dimensions, context-aware social interactions (greeting, conversation, compliments, help, arguments, apologies, favors and invitations) and causal event history.
- Contextual object interactions, persistent storage containers with public/private/restricted access, ownership and granted permissions, adult-only revocable consent requests for non-explicit affection, and abstract trespass detection with witness/security response and fines.
- JSON snapshot round-trip with schema and reference validation.
- Atomic file-based manual save slots, SHA-256 integrity checks, previous-generation backup recovery, preservation of the previous save when atomic replacement fails, POSIX directory-entry fsync after atomic replacement and rotating autosaves.
- Route graph with mode-aware shortest-time pathfinding, player travel, persistent NPC journeys, temporary/permanent road closures with timed reopening, hourly car-traffic profiles and rush-hour routing, scheduled public-transport line closures with automatic/manual restoration, scheduled bus/tram/metro/train/ferry line services with headways, intermediate-stop timing, multi-line connections, timed transfers, walking access/egress, per-boarding fare transactions and owner-bound, issuer-bound time-limited passes for selected modes and lines belonging to the issuing operator, owned/shared motor vehicles, driver permissions, fuel consumption, refueling, odometers, condition wear and paid repairs.
- Regional weather states (temperature, rain/snow, wind and visibility) that alter travel times by transport mode.
- Scheduled regional weather transitions applied on the simulation clock and persisted across saves.
- Deterministic sample district scenario.

## Test status

**519 test cases in the current suite; CI expects 519 Ubuntu passes and 518 Windows passes plus one intentional case-filesystem skip on Windows**. The current source inventory is 455 kernel/bridge/domain, 42 SaveStore and 22 scenarios, including 38 NPC claim/acquisition-provenance regressions (21 claim/assertion and 17 acquisition-provenance tests). The latest completed exact-SHA baseline before this implementation covers 502 tests; the 519-test source is not VERIFIED until its own exact-SHA CI matrix and CodeQL complete. Latest completed exact-SHA baseline before the current implementation: [CI #619](https://github.com/progliodario/game-design-masterplan/actions/runs/50716692764) and [CodeQL #428](https://github.com/progliodario/game-design-masterplan/actions/runs/50716692782) completed on `8b66ed8e2fdb5354d3a24f32691bc2bb3980a358`; all 10 CI jobs and both CodeQL analysis jobs succeeded. Ubuntu passed 502 and Windows passed 501 plus one intentional case-insensitive filesystem skip. The separate content-manifest suite passed 13 tests; repository integrity checked 76 numbered documents, sequential section numbering, 139 local Markdown links and content-schema parity. The version-2 staged-file checksum regression and successful legacy version-1 journal recovery regression are included in this verified suite. This baseline verifies the claim/assertion milestone immediately before the current acquisition-provenance increment; check the current HEAD's own live CI/CodeQL runs before claiming verification.

## Run tests
```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```
Python 3.11+ recommended. Python 3.10 reached end of life on 2026-10-01. No third-party dependencies.

## Run sample scenario
```bash
PYTHONPATH=src python run_demo.py
```

## Current limitations
- SaveStore uses atomic file replacement, checksum validation, one previous-generation backup, rotating local autosaves and cross-platform slot IDs with case-insensitive lookup and Windows reserved-name rejection. It is not yet integrated with an engine UI, cloud sync or encryption. SaveStore serializes save, autosave, load, list and delete operations across processes with a persistent OS-released lock file; orphaned temporary files are reclaimed only while holding the same cross-process lock; network filesystems and external writers that ignore the lock remain outside the guarantee. Schema migrations are implemented sequentially through v28.
- NPC commute planning supports authored foot/bike/car routes, departure-time transit schedules and arrival-deadline transit planning with a latest-feasible-departure search; autonomous transport-mode selection is not yet implemented. Hourly car-traffic profiles affect route choice at departure time, but there is no live vehicle counting, emergent congestion, traffic-light logic, crowding, live disruptions or mid-journey rerouting. Cross-midnight arrival windows are not yet modeled. Weather forecasts can schedule deterministic regional state changes; physical climate/front generation and seasonal forecast models remain future work.
- Need rates are scaffolding values, not final balance or scientific physiology.
- Jobs not linked to a business still use synthetic employer accounts with a large test balance. Business-linked payroll uses actual business cash.
- Automatic eviction/legal procedures, property purchase/mortgages, lease negotiation, shared co-tenancy, appliance-driven utility consumption, physical utility networks, deposits held in escrow, taxes and landlord maintenance obligations are not implemented yet.
- Public transport supports scheduled multi-line journeys with first/last-mile walking, a fixed transfer buffer, fare per boarding and scheduled NPC commutes; walking between platforms, fare zones, fare caps, calendar-based fare products, cross-operator pass settlement, passenger capacity, fleet positioning, real-time tracking and autonomous disruption generation remain future work. Authored temporary/permanent line closures are supported. Vehicle support currently covers fuel-powered cars, motorcycles, vans and trucks; electric drivetrains, component-specific vehicle damage and passenger seating are future work. Road closures are authored events, not a fully autonomous traffic/incident simulation. Trespass detection is a deterministic prototype rule, not a full police/court system. Autonomous activity selection is a first priority planner, not a full long-horizon NPC AI. No UI, rendering, networking, engine integration or packaged game.

This prototype validates data rules and exposes design gaps. It must not be mistaken for a playable vertical slice.


### Save interruption and low-storage fault injection

The SaveStore regression suite injects `ENOSPC` during temporary-file fsync and verifies the previous primary remains loadable and the in-process temporary file is cleaned. Subprocess tests terminate the writer abruptly both before atomic replacement (the previous primary remains valid and the orphan temporary file is ignored) and after replacement but before directory fsync (the new primary and previous-generation backup both remain loadable). A separate test injects directory-fsync failure after replacement and verifies the new primary is already committed and loadable even though the caller receives an I/O error. The public cleanup operation and the next save reclaim only narrowly matched SaveStore temporary filenames while holding the shared directory lock; unrelated `.tmp` files and symlinks are preserved. This is safe only for cooperating processes on local filesystems where advisory locks work.


### Cross-process SaveStore serialization

Each SaveStore directory uses a persistent `.save-store.lock` file with an OS-managed advisory lock (`fcntl.flock` on POSIX and `msvcrt.locking` on Windows). Save, autosave, load, list and delete operations take the same exclusive lock, so separate processes cannot race generation selection, backup rotation or autosave renames. The OS releases the lock if a process exits unexpectedly; the lock file itself is intentionally retained. A two-process regression forces both writers to contend after reading the primary and verifies sequential generations and a valid previous-generation backup. This does not provide network-filesystem guarantees; use a local filesystem with working advisory locks.


### Orphaned temporary-file reclamation

After acquiring the directory-wide advisory lock, SaveStore can remove abandoned primary-write files matching its exact `.<slot>.<8-character-token>.tmp` pattern and interrupted backup-copy files matching `<slot>.json.bak.tmp`. A public `cleanup_orphaned_temps()` operation returns the number removed, and every save/autosave reclaims them before starting a new write. The lock prevents a cooperating active writer from owning a matching temp file during cleanup. Unrelated temp files and symlinks are left untouched. Network filesystems and processes that bypass SaveStore's lock are not qualified; no age-based deletion or broad `*.tmp` sweep is used.


## Engine-neutral host boundary (reference v1)

`lifesim.engine_bridge.SimulationBridge` exposes the authoritative world clock, bounded event pages, whole-minute world advancement and detached JSON-compatible snapshots. The bridge serializes calls and returns copied DTOs; it does not expose live kernel entities. The engine decision remains open. This reference façade is not an engine plugin, gameplay command API, packaged build or proof of a playable 3D integration. See [the bridge contract](../../docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md).


## Host command port and compact read model (reference v1.1)

The bridge now maps seven player/NPC actions directly to existing kernel methods: object interaction, travel, social interaction, explicit memory sharing, direct event observation, purchase and product consumption. Stable command IDs, SHA-256 request fingerprints and persisted event-log receipts make identical retries idempotent, including after world snapshot restore. A compact `read_person` model supports targeted UI refresh. These additions do not select or integrate an engine; SaveStore and the production host adapter remain future work. See [the bridge contract](../../docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md).


## Nearby-entity and interaction-option reads (reference v1.2)

`SimulationBridge.read_nearby` returns bounded, stable pages of co-located people and interactables. Interaction verbs respect existing public/owner/permission checks; results are detached and do not mutate simulation state. The definition of nearby is the same route-node location, not a geometric radius. See [the bridge contract](../../docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md).


## Explainable activity-plan host read

`SimulationBridge.read_activity_plan(person_id)` returns a locked, detached JSON-compatible decision trace from the same deterministic planner used by the kernel. It is read-only and exposes candidate availability reasons and the selected activity without leaking live domain objects. See the [SimulationBridge contract](../../docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md).


## Explicit NPC memory communication (reference v1.6)

A sixth idempotent bridge command, `share_memory`, delegates to the kernel and transfers one existing event to a co-located recipient. The resulting `npc.memory_shared` event carries detached source evidence; the recipient memory read model labels the record `communication`, without claiming belief or comprehension. See the [bridge contract](../../docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md).


## Direct NPC observation provenance (reference v1.7)

The seventh idempotent bridge command, `observe_event`, records a conservative direct witness event only when the observer is a non-participant co-located with all source participants at the source event's current simulation tick. The read model labels this evidence `observation`, separate from participation and communication. This is not a full sensory/occlusion model. See [the bridge contract](../../docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md).


## Memory evidence payload validation

The kernel now rejects malformed source payloads through a shared JSON-detachment helper before either memory communication or direct observation can append a new evidence event. This turns unsupported objects and non-finite numbers into normal rejected bridge commands, rather than raw serialization exceptions. See [the bridge contract](../../docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md).


## Bounded NPC memory history pagination (reference v1.9)

`read_memories(person_id, limit=64, before_sequence=None)` keeps its default latest-page behaviour and adds an exclusive event-log cursor for reading older records. Responses expose `next_before_sequence` only when older evidence remains; each page is chronological and detached. See [the bridge contract](../../docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md).


The NPC memory evidence path supports explicit `infer_memory` hypotheses backed by two to eight remembered events. The resulting evidence retains source IDs and detached event metadata and is labelled `inference`; an in-person share preserves the nested hypothesis status. This is an explicit provenance record, not automatic reasoning or a calibrated confidence model.


NPC knowledge also supports explicit counter-evidence through `contest_memory`. A held inference can be marked contested by one to eight distinct remembered events; the event preserves both sides, reports `resolution_status=unresolved`, and can be shared without promoting either account to fact. This is an evidence record, not automatic adjudication.


Social retellings now carry a stable root event ID, ordered lineage and transmission depth. Chains stop at eight hops and malformed lineage is rejected; a retelling is not counted as independent root evidence.


## Sender-authored NPC retelling variants (reference v1.11)

The share_memory command can carry a structured paraphrase, summary or uncertain account alongside the untouched original source payload. Reporter and immediate source-event IDs are retained in an ordered history across relays; later accounts append instead of replacing earlier ones. Each account is JSON-bounded to 16 KiB and the history to eight entries. This records authored versions without claiming truth, belief, automatic semantic drift or independent corroboration.


## Bounded multi-recipient NPC memory propagation (reference v1.12)

The tenth idempotent host command, `share_memory_many`, fans one owned event out to two through eight distinct co-located recipients. Every target is prevalidated before delivery; each recipient receives its own communication event and memory reference, while all branches preserve the same root source and copied retelling history. Later relays keep distinct immediate lineage, making convergent branches traceable without treating them as independent roots. The operation is bounded and retry-safe; it does not infer corroboration, belief, confidence or truth. See the [bridge contract](../../docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md).


## Windows SaveStore lock contention

The Windows advisory-lock path retries `EACCES` from non-blocking `msvcrt.LK_NBLCK` at 50 ms intervals instead of relying on `LK_LOCK`'s fixed ten-attempt ceiling. Other errors propagate. The regression injects twelve contention responses before success, with no ten-second test delay. See [save-slot recovery design](../../docs/56_SAVE_SLOTS_AUTOSAVE_AND_RECOVERY.md).

## Typed NPC acquisition provenance (DEC-042)

`lifesim.provenance.read_evidence_acquisition_metadata(world, event_id)` returns a frozen, detached DTO for explicit `npc.memory_observed`, `npc.memory_shared`, `npc.memory_inferred` and `npc.memory_contested` records. It separates the direct observer from the account author, recipient, communication channel and source-event IDs. Relay lineage is preserved in order and validated hop by hop, including copied source snapshots. Missing legacy lineage remains unknown; malformed, stale, dangling, cyclic or reversed paths are incomplete. A co-located observation is only evidence that the kernel recorded co-location at the source tick; it makes no sensory, attention or comprehension claim. Inferences and contestations retain their explicit source sets without being relabelled as direct observation. The projection is read-only and does not change schema v28, event history, NPC memories or behaviour; it does not yet classify evidence as dependent, independent or unknown.
