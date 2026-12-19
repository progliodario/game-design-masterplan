# Technical Architecture Proposal / Proposta di architettura tecnica

**Status:** PROPOSED — to be validated by a vertical-slice benchmark.  
**Leading engine candidate:** Unreal Engine 5.9.  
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

Unreal Engine 5.9 is the leading candidate because its official 5.9 documentation covers World Partition, Mass Entity/Mass Gameplay, Android scalability profiles and detailed performance profiling. It is not approved as final until the project demonstrates acceptable performance on both target platforms.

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

Lumen on mobile is documented by Epic as experimental for high-end Android configurations; therefore the game must not rely on mobile Lumen as a baseline requirement. A baked, hybrid or otherwise scalable lighting plan must be evaluated.

## 3. World architecture

### World Partition and region streaming
Use a large-world data layout with streamable cells and hierarchical level of detail. Only nearby and relevant regions are fully loaded. Streaming boundaries must be hidden behind geography, travel transitions or other natural moments.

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

A utility-based decision layer or StateTree/behaviour framework can control important actions. Mass Entity is a candidate for high-volume data-oriented crowd and traffic agents. High-fidelity named NPCs can use actor-based logic where needed.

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

Epic's current Unreal Engine licensing page states standard game royalties are 5% after the first US$1 million in lifetime gross product revenue, with specific exemptions and conditions. The project is not currently optimizing for commercialization, but license terms must be rechecked before any release or commercial distribution. See [Epic licensing](https://www.unrealengine.com/license) and [the December 10, 2026 EULA update](https://www.unrealengine.com/news/whats-changing-in-the-unreal-engine-eula-with-5-9?lang=en-US).

## 12. Mandatory prototype gates

The engine choice must pass all of these before being locked:
1. Package a minimal Windows build.
2. Package an Android build on the reference device.
3. Stream a multi-cell outdoor area without visible stalls.
4. Load and save persistent state for NPCs and the environment.
5. Simulate a crowd with multiple LOD tiers.
6. Maintain the target frame rate for a sustained test.
7. Measure memory, storage, thermal and loading behaviour.
8. Confirm all required tools and assets fit the zero-spending policy.

If Unreal fails a mandatory gate, benchmark alternatives using the same project scene and workload rather than choosing an engine based on marketing claims.

## 13. Official technical references

See [Technical References](11_TECHNICAL_REFERENCES.md).
