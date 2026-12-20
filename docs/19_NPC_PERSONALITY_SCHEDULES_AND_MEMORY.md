# NPC Personality, Schedules and Memory / Personalità, routine e memoria degli NPC

**Status:** PROPOSED — behavioural model for persistent inhabitants.

## 1. Core promise

Named NPCs must feel like people with independent lives, not props waiting for the player. They should have understandable priorities, incomplete knowledge, changing plans and continuity across sessions. Background population can be more abstract while still contributing to a coherent society.

## 2. NPC identity profile

A persistent profile may contain:
- stable ID and appearance reference;
- age/life stage as defined by the project;
- languages and communication preferences;
- personality dimensions represented as continuous or categorical data;
- interests, habits and preferred activities;
- needs and constraints;
- skills, education and occupation;
- household, home and regular locations;
- relationships and caregiving responsibilities;
- financial and property state;
- goals, commitments and schedule;
- memories and knowledge;
- current simulation tier and last update time.

Do not encode personality as a single stereotype label. Traits influence tendencies but do not dictate every action.

## 3. Behaviour dimensions

Candidate dimensions include sociability, patience, conscientiousness, curiosity, risk tolerance, adaptability, assertiveness and preference for routine. They should be tested for interaction effects and should not be used as deterministic proxies for sensitive identity attributes.

Behaviour is also shaped by:
- current needs;
- time pressure;
- resources and skills;
- relationships;
- local environment;
- learned information;
- obligations and prior outcomes.

## 4. Daily schedules

Schedules are plans with flexibility, not rigid teleport scripts. They include:
- recurring anchors such as work, study, care and sleep;
- travel time and route feasibility;
- optional activities;
- contingency windows;
- priority and cancellation rules;
- social appointments and commitments.

If an NPC misses an activity, the system should record why and decide whether to resume, reschedule or abandon it. Schedules must account for distance, opening hours, weather and transport availability.

## 5. Goals and planning

Each NPC can hold:
- long-term goals;
- medium-term projects;
- short-term tasks;
- immediate needs.

A plan has preconditions, expected time, cost, destination, risk and fallback. Plans are interrupted by events and replanned when the world changes. NPCs should not possess omniscient information about the player or the world.

## 6. Memory and social knowledge

Store salient events, not a frame-by-frame diary. A memory includes:
- what happened;
- who was involved;
- where and when;
- direct observation, communication or inference source;
- confidence;
- importance and retention;
- emotional/salience tags;
- links to future decisions.

Knowledge spreads through plausible communication channels. Rumours can be distorted, delayed or rejected. A character should not react to information they could not have obtained.

## 7. Conversation and social interaction

Conversation content should be contextual and state-aware:
- relationship history;
- current mood/needs;
- topic knowledge;
- location and social norms;
- available time;
- privacy/visibility;
- language and communication ability.

The initial prototype can use authored dialogue fragments with structured variables. Avoid depending on online generative services or paid APIs; the project must remain playable offline and within the zero-spend target.

## 8. Relationship state

Represent each person's view separately. A relationship edge can contain familiarity, trust, affinity, respect, tension, attraction where relevant, boundaries, expectations, shared commitments and significant memories. These are not one combined score.

Consent is explicit, current and revocable. Adult intimate content requires adult characters and consent. A prior relationship or prior consent does not imply consent to a new interaction.

## 9. Population tiers

Named and nearby NPCs receive deeper simulation. Background residents can be represented through schedules, statistical state and event summaries. Promotion to a higher tier reconstructs the agent from persistent state and should not create a new person.

## 10. Diversity and fairness

- Avoid identical schedules and copied personality bundles.
- Avoid deterministic caricatures.
- Use history and context to explain behaviour.
- Ensure NPCs can disagree, change their mind and surprise the player within plausible limits.
- Do not assume every NPC wants romance, children, career advancement or high income.
- Include meaningful solitary, family, friendship, caregiving and professional life paths.

## 11. Debugging and authoring tools

Developer view should expose:
- current need/goal/plan;
- schedule and missed commitments;
- memory provenance;
- relationship edges from both perspectives;
- knowledge and confidence;
- last update and simulation tier;
- event causes for recent decisions.

## 12. Reference implementation checkpoint

The Python reference kernel now supports an explicit interruption operation for an active personal activity. It records the reason, elapsed/remaining duration and relevant product in the causal event log, clears the active activity without applying its need relief or consuming its product, and allows the existing need planner to choose a new activity from current state. This is a narrow first step toward interruptible plans; it does not yet implement queued goals, memory provenance or general-purpose plan scheduling.

## 13. Reference planning transparency checkpoint

The reference kernel now exposes a read-only explanation of autonomous activity selection. It returns occupation blockers, ordered candidates, threshold/resource/location/social availability reasons and the selected deterministic action. The existing planner uses this same result, preventing a separate debug explanation from drifting away from real selection. The result is a detached transient DTO, not a persisted memory or goal queue.

## 14. Acceptance tests

- NPC identity and key state survive save/load and streaming.
- Schedules respect travel time and opening hours.
- Interruptions generate coherent replanning.
- NPC knowledge has provenance and does not become omniscient.
- Similar NPCs still show meaningful behavioural variation.
- Relationship changes are explainable and asymmetric where appropriate.
- Long-running simulations do not produce impossible needs or infinite loops.


## 15. Event-backed memory evidence — reference increment

The reference host bridge now exposes `SimulationBridge.read_memories(person_id, limit=64)`. It projects the NPC's existing participant-linked event IDs into a bounded, detached chronological evidence view. Each record preserves the causal event's timestamp, kind, cause, participants and payload. The provenance label is deliberately narrow (`participant_event`): participation in an event is not proof of conscious perception, comprehension or later recall. Confidence remains unset and retention is currently the event-log lifetime; neither is fabricated by the adapter. Explicit observation, communication, inference, knowledge-sharing and decay rules remain future work. The snapshot schema and legacy `Person.memories: list[str]` representation are unchanged.


## 16. Explicit communication provenance — reference increment

The kernel and host bridge now support an explicit `share_memory` command for one remembered event between two distinct co-located people. The sender must already have the source event in their own memory references; the recipient must not already have it. The initial channel is intentionally limited to `in_person`. A successful transfer emits a causal `npc.memory_shared` event carrying a detached copy of the source event's metadata and payload, and the recipient's read model labels it `communication`, distinct from generic `participant_event` history. This is evidence that a transfer action occurred, not proof of belief or comprehension; confidence remains unset. Phone/online communication, rumours, inference, forgetting and long-run memory effects remain unimplemented.


## 17. Direct observation provenance — reference v1.7

A seventh host command, `observe_event`, records direct co-located witnessing of an event at its current simulation tick. The source event must have participants, must be timestamped at the current world clock, and the observer must be a non-participant located with every participant. The kernel emits `npc.memory_observed` containing detached source evidence and labels the memory read-model provenance `observation`. This conservative rule deliberately does not infer visual range, line of sight, hearing, attention, sensory capability or comprehension. Stale events and remote observers are rejected. Two regressions cover successful observation/readback/idempotent retry and rejection of remote, stale and participant cases. The legacy memory ID list and snapshot schema v28 remain unchanged.


## 18. Source evidence payload validation

The two memory-evidence transfer paths share a strict JSON-detachment helper. A malformed source payload (for example a Python object, NaN or a cycle) is rejected as a domain validation error. The bridge records a normal rejected command receipt without appending a partial `npc.memory_shared` or `npc.memory_observed` event. This preserves the existing event-log and snapshot representation; it does not change the evidence semantics or confidence model.


## 19. Bounded memory history reads

The memory read model now supports older-page traversal with an exclusive `before_sequence` cursor while retaining the existing newest-page default. Each response exposes `next_before_sequence` only when earlier personal evidence remains. This makes long-running histories accessible in bounded reads without truncating the underlying event-backed memory list or changing retention. Pagination is read-only and uses authoritative event-log sequence numbers; it does not introduce a belief or confidence model. A later event appended between page requests does not change an already-issued cursor: older pages remain stable, while a fresh latest-page read includes the new evidence.


## 20. Evidence-linked inference hypotheses — reference increment

The reference kernel and host bridge now expose an explicit `infer_memory` operation. An NPC can record a hypothesis only from two to eight distinct source events already present in that NPC's memory. The event stores the source IDs and detached source metadata/payload, the inference label and an explicit `hypothesis` epistemic status. The memory read model labels it `inference`, and the existing in-person communication path can relay the hypothesis while preserving its source kind and hypothesis status. This is a provenance-safe record operation, not an automatic reasoning engine: it does not establish that the hypothesis is true, assign calibrated confidence, resolve contradictions, or alter relationships/plans. Three regressions cover evidence ownership and validation, command idempotency, inference readback and sharing without promoting a hypothesis to fact. No person-state field or save-schema migration is introduced.


## 21. Explicit counter-evidence and unresolved contestation — reference v1.9

The reference kernel and bridge now support `contest_memory`: an NPC can attach one to eight distinct remembered counter-evidence events to an existing inference hypothesis that it already holds. The resulting `npc.memory_contested` record preserves detached copies of both the hypothesis and counter-evidence, labels the epistemic state `contested` and the resolution state `unresolved`, and does not erase or rewrite the original hypothesis. The memory read model exposes `contestation` provenance and the two explicit status fields. The existing communication path can relay the contestation without silently resolving it. Four regressions cover evidence ownership and validation, malformed evidence atomicity, readback/idempotency and relay. No confidence score, automatic adjudication, plan/relationship effect or save-schema migration is introduced.


## 22. Bounded source lineage for social retelling — reference v1.10

Memory sharing now carries a stable root event ID, the ordered event lineage and a transmission depth. Retelling an already-shared record extends the existing lineage rather than presenting the retelling as a new independent root. Transmission is bounded to eight hops; malformed or inconsistent lineage is rejected before an event is appended. Legacy shared events without lineage metadata are handled conservatively by reconstructing the immediate root from their stored source event ID. Three regressions cover two-hop lineage, the depth bound and malformed lineage rejection. This is provenance tracking, not a model of semantic distortion, belief or independent corroboration.


## 23. Sender-authored retelling variants — reference v1.11

The share_memory command now accepts an optional structured retelling with a bounded JSON-object content and one of three explicit modes: paraphrase, summary or uncertain. The original source event payload remains separately preserved and detached. Each retelling-history entry identifies the sender and the exact communication event on which the account was based; relays inherit prior entries, and a sender can append a new account without replacing earlier ones. History is capped at eight entries and each content object at 16 KiB. Invalid mode, shape, non-JSON values, oversized content or malformed stored history is rejected before an event is appended. This records authored accounts, not semantic truth, belief, credibility or independent corroboration; no automatic distortion or adjudication is performed.


## 24. Bounded multi-recipient propagation and convergent lineage — reference v1.12

The reference kernel and bridge now support `share_memory_many`, a bounded in-person fan-out to two through eight distinct recipients. The sender must hold the source event, every recipient must be co-located and must not already hold that source, and the complete recipient set is validated before the first delivery event is appended. Each recipient receives a separate `npc.memory_shared` event with its own event identity and the same original root; authored retelling history is copied through the existing detached validation path. Stable command IDs make the fan-out idempotent. Separate recipient branches can later converge on one person while retaining their distinct immediate lineage and shared root, so repeated branches remain recognizable as descendants of one source rather than independent roots. Two regressions cover fan-out/readback/retry plus branch convergence, and rejection of invalid recipient sets without partial delivery. This is bounded delivery and provenance only: no automatic evidence counting, corroboration, belief or truth adjudication is introduced.


## 25. Causal source-root reconciliation — reference v1.13

The memory read model now follows causal source references through shared, observed, inferred and contested events. It reports an ordered, deduplicated source_root_event_ids list and distinct_source_root_count for each record. Convergent communication branches descended from the same original event therefore remain one root even when the recipient holds multiple separately identified delivery events. Inference roots are recursively resolved through their cited evidence. Contestation exposes hypothesis-side and counter-evidence root lists separately while retaining epistemic_status=contested and resolution_status=unresolved.

This prevents a repeated relay from being presented as a second distinct source root, but does not establish independence between different root events. Distinct roots can still share an author, observer, underlying incident or other dependency. No reliability weighting, corroboration score, confidence, automatic resolution or NPC behavioural effect is introduced. Malformed, dangling and cyclic source graphs fail closed at read time. No save-schema migration is required.


## 26. Conservative evidence independence and source reliability — design contract

Document 75 defines a claim-relative dependency model over causal roots, observers, information paths, incidents and instruments/channels. Each dimension returns dependent, independent or unknown; missing or ambiguous provenance never becomes independence. It distinguishes independent observers of one shared incident from multiple retellings of one account, and separates honesty, competence, recall quality, access and communication fidelity. Document 76 now specifies the prerequisite identity contract: structured versioned claim identity, separate assertion polarity, explicit incident links and no inferred linkage from event roots. These are coordinated proposed contracts only. They introduce no numeric reliability/confidence, truth adjudication, automatic NPC behaviour or save-schema migration. The next implementation step remains owner approval of a bounded claim vocabulary and narrow domain, followed by explicit acquisition metadata and a read-only classifier.


## 27. Iterative NPC evidence-graph traversal — reference hardening

The detached memory read model now resolves source-root dependencies with an iterative depth-first walk and a request-local memo table. This avoids Python recursion-limit failures on deeply nested inference/contestation evidence and avoids repeatedly walking shared subgraphs within one read. Root ordering, deduplication, separate contestation sides, and fail-closed malformed/dangling/cycle checks are preserved. The cache is transient; no persisted data, snapshot schema or epistemic meaning changes. Regression coverage includes an inference chain deeper than the normal Python recursion limit.
