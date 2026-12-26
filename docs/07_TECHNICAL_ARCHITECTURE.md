# Technical Architecture Proposal / Proposta di architettura tecnica

**Status:** APPROVED PROVISIONAL PRODUCTION ARCHITECTURE under DEC-047 for Godot 4.8; detailed system designs remain proposals and comparative Windows/Android benchmarks plus target-device qualification remain OPEN.  
**Selected bootstrap engine:** Godot 4.8-stable Standard/GDScript (provisional).  
**Alternative benchmark candidate:** Unreal Engine 5.9.  
**Targets:** Windows and Android.

## 1. Selection criteria

The engine must support:
- realistic 3D at high visual quality;
- large-world streaming and persistent world state;
- Windows and Android packaging;
- animation, vehicles, audio and physics;
- large populations with scalable simulation;
- profiling on real Android hardware;
- modular native code and automated test workflows;
- a zero-upfront-spend toolchain.

Godot 4.8-stable Standard/GDScript was provisionally selected under DEC-047 using the delegated authority in DEC-038, official Windows/Android export support, the MIT licence and a lower-complexity zero-royalty bootstrap. This enables production work immediately; it does not claim that Godot is faster or visually superior to Unreal. Unreal Engine 5.9 remains a viable alternative because of its mature large-world, crowd, animation and authoring tooling. Keep the decision reversible until equivalent packaged workloads and physical Windows/Android measurements cover frame-time, memory, streaming, simulation load, save/load and sustained mobile thermals.

## 2. Rendering and platform strategy

### Windows
- High-fidelity rendering path.
- High-detail shadows, geometry, materials and lighting according to target GPU.
- 1080p/60 fps is the initial baseline goal; higher resolutions and refresh rates are stretch targets.
- Use scalable quality settings, dynamic resolution where appropriate, and CPU/GPU profiling.

### Android
- Device-specific quality profiles, with a clear high/mid/low tier.
- Optimize draw calls, overdraw, material complexity, memory, streaming and thermal behaviour.
- 1080p/60 fps is a goal on a named reference device, not a guarantee across all Android phones.
- Provide lower rendering resolution, shadow distance, crowd density, effects and simulation detail on weaker devices.
- Test sustained performance after thermal soak, not only a short benchmark.
- Do not depend on experimental mobile features for core game quality.

Engine-specific note for the Unreal comparison only: Epic documents Lumen on mobile as experimental for high-end Android configurations. If Unreal is benchmarked, do not assume mobile Lumen is a viable baseline; compare baked, hybrid and scalable lighting. This is not a claim about Godot renderer capabilities.

## 3. World architecture

### Region streaming and large-world cells
Use the engine's equivalent of streamable world cells and hierarchical level of detail. Only nearby and relevant regions are fully loaded. Streaming boundaries must be hidden behind geography, travel transitions or other natural moments. Unreal's World Partition is one candidate implementation; the production architecture must not depend on that Unreal-specific API.

World data is divided into:
- static authored geography;
- procedural or rule-generated content;
- persistent state overlays;
- region-level services and simulation data;
- save data and versioned world metadata.

Do not attempt to hold the entire world, every interior and every NPC actor in memory simultaneously.

### Interiors
Interiors should be modular room/building kits with data-driven access rules, occupancy, ownership and state. High-priority buildings receive handcrafted layouts. Lower-priority building groups may use modular procedural layouts subject to quality review.

### Persistent world changes
Store persistent changes as compact state, not as permanently instantiated actors. Examples include ownership, damage, unlocked access, placed objects, business state, NPC schedules and relationship outcomes.

## 4. NPC simulation layers

A central simulation model is independent from character rendering. Each NPC has a persistent identity and a state record.

| Layer | When used | Simulation approach |
|---|---|---|
| L0 — Full | Near the player or in a critical scene | Full character actor, animation, perception, interactions and high-frequency AI. |
| L1 — Local | Same neighbourhood, outside view | Scheduled activities, simplified movement and event updates. |
| L2 — Regional | Distant region | Time-step simulation of needs, work, relationships and travel outcomes. |
| L3 — Strategic | Outside active regions | Aggregate population, economy and event simulation; update at coarse intervals. |

Transitions between layers must preserve the same logical identity and state. LOD cannot cause an NPC to teleport, duplicate, forget a major event or gain/lose arbitrary possessions.

### NPC data model
Proposed persistent data:
- stable unique identifier;
- appearance/personality/traits;
- age and life stage;
- needs and health state;
- home, work, education and schedule;
- skills and resources;
- relationships and family links;
- memories and knowledge with importance/decay;
- goals, plans and current commitments;
- inventory and property references;
- legal, social and economic state;
- last simulated time and current LOD.

### Decision architecture
Use a layered system:
1. needs and constraints;
2. goals and priorities;
3. action selection;
4. plan execution;
5. perception and interruption;
6. memory and outcome update.

Use a utility-based or otherwise explainable decision layer for important actions. High-volume crowd and traffic agents need data-oriented simulation, batched updates and promotion/demotion between LOD tiers. If Unreal is reactivated, StateTree/Mass Entity are candidate implementation tools; with Godot, an equivalent engine-independent model and host adapter are required. High-fidelity named NPCs can use full scene actors where needed.

## 5. Simulation time and causality

The world uses a simulation clock independent from render frame rate. Systems subscribe to time steps appropriate to their importance:
- frame-level: movement, active physics and immediate interaction;
- short interval: nearby NPC decisions, vehicle control and local environment;
- minute/hour: schedules, needs, work and business activity;
- day/week: wages, expenses, regional demand, relationships and institutions;
- event-driven: injuries, alarms, ownership changes, major incidents and player choices.

Randomness is seeded and logged where deterministic reproduction is useful. Every meaningful event should have an event record with cause, participants, time, affected systems and resulting changes.

## 6. Core systems and ownership boundaries

Proposed modules:
- World/Region Streaming;
- Time and Calendar;
- Weather and Environment;
- Character and Needs;
- Skills and Education;
- NPC Identity, Memory and AI;
- Relationship and Family;
- Economy, Banking and Employment;
- Property, Inventory and Items;
- Vehicles and Transportation;
- Access, Law and Justice;
- Audio and Animation Interaction;
- Save/Load and Version Migration;
- UI, Input and Accessibility.

Systems communicate through typed events and stable data contracts. Avoid circular dependencies and monolithic player-controller logic.

## 7. Procedural content

Procedural generation should create variety inside authored rules, not replace quality control. Use seeds and versioned generators so a saved world remains stable across sessions and engine updates.

Candidate generated content:
- road and street variation;
- building placement and non-critical layouts;
- resident schedules and population traits;
- weather patterns;
- local events;
- economic fluctuations;
- contextual dialogue variations.

Critical story-like events, landmarks, important buildings and high-impact NPCs can be handcrafted.

## 8. Save architecture

Requirements:
- multiple named manual slots;
- periodic autosave;
- event-triggered autosave for critical transitions where appropriate;
- atomic write pattern (write new snapshot, verify, then promote);
- rolling backups;
- checksums or equivalent corruption detection;
- schema version and migration path;
- recovery to last known-good snapshot;
- test cases for crash, force-close, low storage and interrupted write.

Save data must not depend on network availability.

## 9. Inputs and UI

Windows baseline: keyboard/mouse; controller support recommended.  
Android baseline: touch-first UI with scalable controls, safe areas, remappable sensitivity and optional controller support.

The same simulation action should be callable from each input layer. Input bindings must not hard-code game rules.

## 10. Audio and animation

Use layered environmental audio and state-driven audio events. Footsteps, surfaces, weather, room acoustics, traffic, crowds and interior/exterior transitions should be data-driven.

Animation coverage should be planned by interaction family: locomotion, object use, doors, furniture, vehicles, social interactions, work activities, needs and injuries. Use shared animation sets where physically appropriate without making all characters look identical.

## 11. Engine and cost licensing

The default procurement rule is no paid marketplace assets, plugins, subscriptions or cloud services. Prefer original content and tools with licenses that permit the intended use.

Godot is MIT-licensed; preserve the required copyright and licence notices and recheck the exact terms for redistributed components. Unreal Engine remains an alternative comparison candidate; its current game licence has a royalty framework that must be rechecked before any commercial distribution. See [Godot licence](https://godotengine.org/license/), [Epic licensing](https://www.unrealengine.com/license) and [the December 10, 2026 EULA update](https://www.unrealengine.com/news/whats-changing-in-the-unreal-engine-eula-with-5-9?lang=en-US).

## 12. Mandatory prototype gates

The provisional engine choice remains reversible; final platform/engine qualification must pass all of these before release:
1. Package a minimal Windows build.
2. Package an Android build on the reference device.
3. Stream a multi-cell outdoor area without visible stalls.
4. Load and save persistent state for NPCs and the environment.
5. Simulate a crowd with multiple LOD tiers.
6. Maintain the target frame rate for a sustained test.
7. Measure memory, storage, thermal and loading behaviour.
8. Confirm all required tools and assets fit the zero-spending policy.

If Godot fails a mandatory gate or the equivalent packaged workload shows an unacceptable limitation, benchmark Unreal using the same project scene, settings and workload rather than choosing based on marketing claims.

## 13. Official technical references

See [Technical References](11_TECHNICAL_REFERENCES.md).


## 14. Owner reference Android device — Xiaomi POCO F7

The first Android reference device supplied by the owner is the Xiaomi POCO F7. Xiaomi's official Italian/global specification pages list:
- Qualcomm Snapdragon 8s Gen 4 mobile platform (4 nm);
- Adreno 825 GPU;
- 12 GB LPDDR5X RAM;
- UFS 4.1 storage, with 256 GB and 512 GB product variants;
- 2772 × 1280 display resolution and refresh rate up to 120 Hz.

This is a useful high-capability Android benchmark device. It is not the minimum supported device and does not prove that the game will sustain 1080p/60 fps. The prototype must measure:
- sustained frame-time percentiles at 60 fps (16.67 ms nominal budget);
- CPU and GPU frame time;
- peak and steady-state memory;
- device temperature and thermal throttling after extended play;
- battery/power behaviour;
- touch responsiveness and UI scaling;
- loading, shader compilation and region streaming stalls.

Use a repeatable benchmark scene and fixed test duration. Record device OS/build, graphics settings, resolution scale, ambient conditions and battery state. The exact owner storage variant (256 or 512 GB) is not currently known and is not required to begin graphics profiling.

Official specification: [Xiaomi POCO F7 specifications — Italy](https://www.mi.com/it/product/poco-f7/specs/).

## 15. Relationship, family and occupation data architecture

### Relationship graph
Do not model a person as having one single relationship label toward another person. Use a graph with multiple typed, time-aware edges and attributes such as:
- relationship type and current status;
- intensity, trust, familiarity and history;
- reciprocity/asymmetry;
- boundaries, expectations and consent;
- shared commitments, memories and significant events;
- visibility/knowledge (who knows what);
- start/end times and transition causes.

Relationship categories are extensible and may overlap (for example, professional and friendly, romantic and non-exclusive, family and caregiving). Do not encode one relationship structure as the default moral standard.

### Family and kinship graph
Represent family as a graph, not a hard-coded household template. Support biological, adoptive, legal, guardian, step, chosen and caregiving links, multiple households, shared custody and multigenerational connections. A character can belong to several overlapping family and care networks. A character's decision not to have children or not to create a family is a valid complete life path.

### Occupation catalogue
Store occupations as data definitions grouped by sector and specialization. A definition can include qualifications, skills, entry requirements, schedule patterns, task templates, pay model, progression, risks, workplace type and simulation tier. This enables hundreds of roles without implementing a bespoke code path for each one. The first release will deeply simulate a smaller subset while retaining a large extensible taxonomy.

## 16. Contextual public/private intimacy

The world model should not force all sensual or affectionate behaviour into private spaces. For consensual adult characters, possible behaviour and NPC responses depend on venue rules, local law, cultural context, visibility, relationship context and the characters' own preferences. The same action may be ignored in one context, draw attention in another, or violate a venue rule elsewhere. Avoid universal moralizing reactions or an automatic privacy requirement. Sexual content remains adult-only and consensual.

## 17. Android tiering after the POCO F7 baseline

The POCO F7 is the first high-capability reference. It should be used to establish a stable high-quality Android profile. Broad Android support still requires a lower-tier matrix and reduced profiles for weaker devices. Do not equate the POCO F7 benchmark with compatibility across all Android devices.


## 18. Engine-to-kernel reference boundary

The first engine-neutral host façade is documented in [document 74 — Engine simulation bridge contract](74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md) and prototyped in `prototype/reference_sim/src/lifesim/engine_bridge.py`.

The reference API owns only the boundary that can be validated without selecting an engine: read the authoritative clock, advance the world in whole simulation minutes, consume bounded causal-event pages and obtain detached JSON-compatible snapshots. The kernel remains authoritative for all domain rules, entities, time and persistence. Engine rendering/input systems must not hold live kernel model objects or advance world time from render-frame deltas.

This is a reference contract, not an integrated adapter. Gameplay commands, compact read models, a kernel-owned persistence port and the production integration remain future work. The Godot 4.8 host bootstrap is now present at production/godot/; Godot is provisionally selected under DEC-047, while comparative packaged-build and physical-device qualification remain OPEN.


## 19. Engine-neutral host commands and read models

The reference host boundary has advanced to contract v1.1. In addition to clock, event and snapshot operations, `SimulationBridge.dispatch_command` exposes five existing kernel operations: interact with an object, travel, social interaction, purchase and consume a product. These are adapters, not copied gameplay rules. Every command uses a caller-supplied stable command ID, canonical request fingerprint and persisted result event so repeated requests cannot execute a purchase, trip or social change twice, even after world snapshot restoration.

`read_person` provides a compact detached data transfer model for UI refreshes. Neither API exposes live kernel entities. The future engine still requires a near-entity/available-interaction read model, a kernel-owned persistence port and an explicit engine-specific adapter after the open benchmark/approval gate.


## 20. Nearby-entity read model

SimulationBridge v1.2 adds bounded, deterministic reads for people and interactables at the same route-node location. The host receives detached IDs/types and only the interaction verbs permitted by the kernel's existing public/owner/permission rules. Stable typed cursors allow pagination; stale cursors are rejected. No geometric proximity or line-of-sight behavior is implied. The production engine adapter and kernel-owned persistence port remain open.


## 21. Reference host persistence port — v1.3

The engine-neutral Python reference now includes `SimulationPersistence` over the existing `SaveStore`. A host passes a `SimulationBridge` to save/autosave and receives a new bridge on load; it does not parse save envelopes or own checksum, migration, backup or lock behaviour. Slot listing and deletion are delegated as well. The adapter captures a detached point-in-time snapshot under the bridge lock and reconstructs a validated World before handing it to SaveStore. This preserves the kernel as the owner of authoritative simulation state and the SaveStore as the sole owner of file-level persistence semantics. The production engine integration, storage-root composition and platform durability qualification remain open.


## 22. NPC activity interruption — reference increment

The reference kernel can explicitly interrupt an active personal activity with a validated reason. The interruption is recorded as a causal event with elapsed/remaining duration and product context; incomplete activities do not consume their product or apply completion-only need relief. The current need planner can then select a replacement activity. The feature reuses the existing persisted activity/event model and does not change the snapshot schema. General goal queues, resumption policies, plan priorities and memory/knowledge provenance remain future work.


## 23. Explainable NPC activity planning — reference increment

`World.explain_autonomous_activity(person_id)` exposes a detached decision trace for the existing deterministic need planner. It reports occupation blockers, six ordered activity candidates, unavailable reasons (threshold, location, resource or social-target constraints), and the chosen action. `plan_autonomous_activity` now delegates to this read-only explanation before starting the selected activity. No snapshot schema change is required, and no new persistent NPC memory is implied. The query is suitable for a future developer inspector or engine read model, but is not yet a production bridge endpoint.


## 24. Host-facing NPC activity explanation — reference v1.4

The engine-neutral `SimulationBridge.read_activity_plan(person_id)` exposes the kernel's read-only deterministic activity explanation as a detached JSON-compatible DTO. It gives a host the exact priority candidates, availability reasons and selected activity without exposing live entities or triggering side effects. The bridge serializes the read under its lock. This supports a future developer inspector and targeted NPC debugging; it is not a player command, persistent memory store or production engine adapter.


## 25. Event-backed NPC memory evidence — reference v1.5

The engine-neutral host read model can now inspect a person's existing event-backed memory references through `SimulationBridge.read_memories`. This is intentionally an evidence projection, not a cognitive model: participant membership is not proof of perception, confidence or understanding. The adapter preserves causal metadata and detached payloads, reports provenance as `participant_event`, and leaves confidence unset. Retention currently follows the event log's lifetime. Explicit perception, communication, inference, knowledge propagation and decay remain unimplemented; the legacy snapshot schema is unchanged.


## 26. Explicit NPC memory communication — reference v1.6

The engine-neutral command port now supports an explicit, idempotent `share_memory` action. It delegates to the kernel, which requires co-location and sender possession of the source event, then records a causal communication event with a detached source-event payload. The recipient's memory read model distinguishes the transfer from generic event participation. This is a narrow, observable transfer mechanic; it does not assert belief, comprehension or certainty, and does not yet model remote channels, rumours or inference.


## 27. Direct NPC observation provenance — reference v1.7

The reference host command port now distinguishes direct observation from participation and communication. `observe_event` delegates to a kernel rule requiring a current-tick source event, a non-participant observer and co-location with every event participant. The resulting causal event stores detached source evidence and is projected as `observation`. This deliberately conservative rule does not pretend to model sensory range, occlusion, attention or comprehension; those require a richer spatial/sensory model. Snapshot compatibility is unchanged.


## 28. Memory evidence payload validation

Source evidence copied by the memory communication and direct observation commands passes through a shared strict JSON-detachment helper. Non-JSON-compatible payloads fail at the kernel boundary with a stable domain validation error, allowing the bridge to record a rejected command rather than propagate encoder exceptions or emit partial evidence events. Existing snapshots and event payload contracts remain unchanged.


## 29. Bounded NPC memory history pagination

The host memory projection now exposes bounded backward pagination over event-log sequence numbers. The latest page remains the default; the returned exclusive cursor retrieves the next older page. This preserves event order, keeps read cost bounded at the returned-record level, and avoids changing the legacy memory reference list or save schema. The bridge validates every reference before returning a page so a dangling older reference cannot remain silently hidden behind a cursor.


## 30. Provisional production host — Godot 4.8

DEC-047 provisionally selects Godot 4.8-stable Standard/GDScript under DEC-038 for the first production game increment. The project resides in production/godot/; the Godot host owns presentation, rendering, input and actor lifetimes, while the Python kernel owns authoritative simulation rules and persistent domain state. The Mobile renderer is an initial Windows/Android portability baseline; renderer suitability, visual quality, frame-time, memory and thermal behaviour are UNMEASURED.

The current bootstrap has a procedural district, a controllable CharacterBody3D, third-person camera, home/interior, contextual interactions, player humanoid, touch HUD and Luca's kernel-backed schedule/route projection. The old player needs/wallet/work-shift loop remains a host-side prototype and the controlled protagonist is not yet a kernel Person. Some local presentation/save state is still separate from kernel SimulationPersistence. The next architectural gate is to unify player identity, needs, wallet/ledger, work, inventory, relationships and persistence behind the SimulationBridge rather than duplicating domain rules. The latest Godot gameplay smoke previously failed on a parse error in main.gd::_build_house() on SHA 697df2c; an indentation fix is present in commit 81cb0ad, awaiting exact-SHA smoke.
