# Simulation Systems Design / Progettazione dei sistemi di simulazione

**Status:** PROPOSED — conceptual architecture, not implementation approval.  
**Design principle:** one coherent world state, many specialized systems, explicit causes and persistent outcomes.

## 1. Simulation kernel / Nucleo della simulazione

The simulation kernel owns:
- world time and calendar;
- stable entity identifiers;
- event dispatch and event history;
- deterministic/random seed management;
- system scheduling;
- save snapshot coordination;
- data schema versions.

Gameplay systems should not directly mutate unrelated systems. They publish typed events or request validated state transitions. This keeps causality inspectable and prevents tightly coupled monolithic code.

## 2. Entity identity and state

Every persistent person, place, business, vehicle and important object receives a stable identifier. Rendering actors are temporary representations and must not be the authoritative identity.

Separate:
- **definition data:** what an entity is in general;
- **runtime state:** what is currently true in this save;
- **presentation state:** meshes, animation, audio and UI;
- **history:** important events and provenance;
- **relationships/references:** links to other entities.

An NPC can be unloaded while their logical state remains available to simulation.

## 3. Time model

Use a world clock independent of frame rate. Each subsystem declares:
- update cadence;
- whether it is event-driven or periodic;
- whether it needs exact elapsed time or coarse elapsed time;
- whether it must run while the player is elsewhere;
- how missed intervals are reconciled after loading.

High-frequency simulation is reserved for immediate physical interactions. Daily and regional processes use coarser updates. Avoid advancing every NPC every rendered frame.

## 4. Event and causality model

An important event record should contain:
- event ID and type;
- world timestamp;
- initiating cause or trigger;
- involved entity IDs;
- location/region;
- preconditions evaluated;
- state changes produced;
- systems notified;
- visibility/knowledge distribution;
- reversibility or correction policy where relevant.

Example chain: rain begins → surface state changes → travel comfort/safety modifiers update → NPC plans may adapt → business footfall may shift → later observations and memories reflect the event.

Events should be explainable after the fact. Stochastic events are permitted, but randomness must be constrained by plausible preconditions and logged with a reproducible seed where useful.

## 5. Needs, goals and plans

NPC decision-making is layered:
1. **Needs/constraints:** rest, food, safety, obligations, resources and personal boundaries.
2. **Goals:** durable priorities such as employment, care, friendship, learning or leisure.
3. **Plans:** ordered actions with preconditions and expected costs.
4. **Action selection:** choose a feasible action using utility, urgency, habits and context.
5. **Execution:** perform, pause, abandon or replan when interrupted.
6. **Outcome:** update needs, knowledge, memory, relationships and commitments.

Do not give every NPC perfect knowledge. Their decisions use what they have perceived, learned or reasonably inferred.

## 6. Memory and knowledge

Memory should be selective rather than a full transcript of every frame. Store salient events with:
- participants and context;
- emotional/importance weight represented as simulation data, not a moral score;
- confidence and source;
- time and decay/retention policy;
- whether the character directly experienced it or heard it from someone else.

Knowledge can be inaccurate, incomplete or outdated. Rumours should have provenance and can change as they spread. NPCs must not magically know unseen player actions.

## 7. Relationship graph

Relationships are multiple typed edges between persistent people, not a single scalar or mutually exclusive label. Each edge can hold familiarity, trust, affinity, tension, shared history, boundaries, expectations, reciprocity and status. Separate what each person feels from what they believe the other person feels.

Consent and personal boundaries are explicit state, not inferred from a relationship label. Adult intimate interactions require adult characters and current consent. Relationship states can change, overlap or end without a universal morality meter.

## 8. Economy and occupations

The economy should start local and expand by layers:
- individual money, inventory, wages and expenses;
- business stock, staffing, costs and revenue;
- district demand, prices and service availability;
- regional supply and transport abstractions.

Job definitions are data-driven. Each includes sector, role, qualifications, skills, schedule, task templates, pay model, progression, risks and simulation tier. Deeply simulate a small initial set; represent other roles through credible schedules, outputs and economic effects until promoted to deeper simulation.

Avoid pretending that every good or service is physically tracked at individual-unit granularity if the performance cost does not improve gameplay.

## 9. Property, access and law

Property records should distinguish ownership, tenancy, occupancy, permissions, locks, keys, maintenance and current condition. Access evaluation is contextual and auditable.

The fictional law system can model rules, witnesses, evidence, reporting, investigation, penalties and social consequences. It should represent uncertainty and institutional limitations rather than instant omniscience. This is a game simulation, not a source of real-world operational criminal guidance.

## 10. World ecology and environment

Environment systems include weather, temperature, lighting, surfaces, sound propagation and selected natural cycles. Environmental changes should influence only systems where the effect is useful and testable.

A small weather model can use fronts, local conditions and transitions. It need not simulate global atmospheric fluid dynamics. Use authored constraints and seeded variation for believable outcomes.

## 11. Simulation LOD and continuity

| Tier | Scope | Update approach |
|---|---|---|
| L0 | Player vicinity / critical scene | Full real-time actor and detailed interaction. |
| L1 | Active district | Simplified movement, schedule and event response. |
| L2 | Distant region | Coarse time-step outcomes for needs, work, travel and relationships. |
| L3 | Inactive world | Aggregated statistics and event summaries. |

Promotion/demotion must transfer state through a canonical data model. Tests must verify no duplication, teleportation, arbitrary inventory changes or forgotten commitments during tier transitions.

## 12. Simulation budgets and graceful degradation

When performance is constrained:
- reduce update frequency for distant agents;
- aggregate low-impact population and economy;
- reduce perception queries and path recalculations;
- cap simultaneous high-fidelity interactions;
- preserve player-critical, save-critical and causal state updates.

Do not silently remove important consequences to maintain frame rate. If a system is abstracted, preserve its meaningful inputs/outputs and record the approximation.

## 13. Observability and debugging

Provide developer tools for:
- inspect entity by stable ID;
- inspect NPC needs, goals, plan and knowledge;
- view event history and cause chain;
- inspect relationship edges;
- inspect property/access evaluation;
- view simulation tier and last update time;
- compare state before/after save/load;
- replay a deterministic test seed.

The simulation must be debuggable. Emergent behaviour that cannot be inspected will be difficult to validate or fix.

## 14. System implementation order

1. Entity identity and world clock.
2. Event bus and save schema.
3. Player movement and interaction.
4. NPC schedule and basic goal selection.
5. Access/property state.
6. Basic work and economy.
7. Relationship graph and memory.
8. Weather/time effects.
9. Simulation LOD.
10. Expanded life, institutions and regional economy.

Order can change when a dependency or benchmark justifies it, but persistence and observability must be established early.
