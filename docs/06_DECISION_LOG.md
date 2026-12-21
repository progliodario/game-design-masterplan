# Decision Log / Registro decisioni

Decisions may be marked APPROVED either by an explicit creator statement or by the agent exercising the creator's standing delegation in DEC-038. Technical recommendations remain PROPOSED until validated or explicitly adopted under that delegation.

| ID | Decision | Status | Rationale / Notes |
|---|---|---|---|
| DEC-001 | The game is an open-world life simulator, not a fixed-story action game. | APPROVED | Explicitly stated in A1, A2, A6, B19 and N121. |
| DEC-002 | The setting is contemporary and modern. | APPROVED | C21-C23. |
| DEC-003 | The world should be very large, open and seamless in experience. | APPROVED | A1, C24, C26, B18. |
| DEC-004 | The world is Earth-inspired and geographically varied. | APPROVED | C25-C28. Exact real/fictional geography remains OPEN. |
| DEC-005 | Player goals are self-selected; there is no mandatory universal life objective. | APPROVED | B19 and A6. |
| DEC-006 | High freedom includes the ability to attempt unlawful actions. | APPROVED | C27 and N121. Success is not guaranteed; consequences are systemic. |
| DEC-007 | The protagonist is extensively customizable. | APPROVED | D35. Exact editor fields remain OPEN. |
| DEC-008 | Multiple camera views must be available. | APPROVED | B13. Specific modes remain OPEN. |
| DEC-009 | 3D is preferred, with high visual definition as a major priority. | APPROVED | B14 and E44. Prototype will test feasibility. |
| DEC-010 | Core actions should receive contextual animations. | APPROVED | E43. Complete animation coverage is an iterative target. |
| DEC-011 | NPCs should be autonomous, varied and not repetitive background props. | APPROVED | J92, J95, N122 and the general answers. |
| DEC-012 | Events should have underlying causes, even when they appear random. | APPROVED | J95. Controlled randomness remains possible. |
| DEC-013 | The soundscape should be realistic and immersive. | APPROVED | F54-F55. |
| DEC-014 | Initial mode is single-player; multiplayer may be considered later. | APPROVED / DEFERRED | G57. Multiplayer implementation is deferred. |
| DEC-015 | Initial platform priorities are Windows and Android. | APPROVED | H65-H66. Other platforms remain future options. |
| DEC-016 | The performance target is 1080p at 60 fps or better on defined reference devices. | APPROVED | H73. Hardware baseline is OPEN; no universal Android guarantee. |
| DEC-017 | Periodic autosave and multiple manual save slots are required. | APPROVED | J84-J85. Interval and slot count are OPEN. |
| DEC-018 | The tone is mature, with a meaningful presence of sensuality and no preachy moralizing. | APPROVED | K99-K100, N122. Explicitness level remains OPEN. |
| DEC-019 | Project spending should be zero. | APPROVED | L112. No paid asset/service without consent; development still needs existing resources. |
| DEC-020 | Documentation must be highly detailed in Italian and English. | APPROVED | M116. |
| DEC-021 | The project should pursue very high completeness and quality. | APPROVED | A8, L105, M113 and related answers; treated as quality ambition, not an absolute guarantee. |
| DEC-022 | Unreal Engine 5.9 is the leading engine candidate. | PROPOSED | Strong visual/open-world toolset; must pass a Windows/Android vertical-slice benchmark. |
| DEC-023 | Use region streaming and hierarchical simulation LOD. | PROPOSED | Required to make a large persistent world feasible on target hardware. |
| DEC-024 | Start with one dense vertical-slice region, then expand. | PROPOSED | Controls risk and validates simulation before content scale. |
| DEC-025 | Prefer an Earth-inspired fictional geography for the first implementation. | PROPOSED | Avoids dependence on real-world mapping/licensing and allows coherent layout. |
| DEC-026 | Offline-first single-player architecture. | PROPOSED | Fits initial mode and zero recurring service budget. |
| DEC-027 | Sexual content is restricted to adult characters and consensual interactions; sexual crimes are not eroticized or explicit. | PROJECT SAFETY RULE | Supports mature adult themes without sexual exploitation. |
| DEC-028 | All purchased tools/assets/services require explicit approval. | APPROVED | Derived from zero-spending target. |

## Change control

- Append a new row; do not silently rewrite an approved decision.
- When a decision changes, preserve the previous state and record the reason.
- A technical benchmark may invalidate a PROPOSED decision, but it does not silently change a creative APPROVED decision.
- If a decision affects scope, performance, cost, safety or existing saves, add impact notes and tests.


| ID | Decision | Status | Rationale / Notes |
|---|---|---|---|
| DEC-029 | Accept all default proposals Q01–Q40 as the design baseline. | APPROVED | Explicit owner instruction; amendments below take precedence where more specific. |
| DEC-030 | Relationship simulation must support a much broader set of overlapping relationship types. | APPROVED | Q15 clarification. |
| DEC-031 | Family simulation must represent diverse family structures without privileging traditional or non-traditional forms. | APPROVED | Q16 clarification; includes childfree and non-family life paths. |
| DEC-032 | Long-term occupation catalogue targets hundreds of roles and specializations. | APPROVED | Q18 clarification; tiered simulation and data-driven expansion. |
| DEC-033 | Privacy is not a blanket requirement for consensual adult affection/intimacy. | APPROVED | Q29 clarification; public/private context and reactions are simulated without moralizing. |
| DEC-034 | Xiaomi POCO F7 is the first Android reference test device. | APPROVED | Q34 clarification; Snapdragon 8s Gen 4, Adreno 825, 12 GB LPDDR5X, UFS 4.1 and 2772×1280 120 Hz display per official specifications. |
| DEC-035 | Windows reference hardware is still to be supplied. | OPEN | Q33; needed to establish minimum and recommended PC profiles. |
| DEC-036 | Unreal Engine 5.9 remains a candidate pending benchmark. | PROPOSED | POCO F7 and Windows prototype must validate sustained frame pacing and feature support. |

| DEC-037 | Add time-limited, mode-scoped public transport fare passes to the reference simulation. | PROPOSED / PROTOTYPE IMPLEMENTED | Technical reference feature only: owner-bound, issuer-bound passes, selected modes, immediate purchase and expiry checked at each scheduled boarding; passes do not cross operator boundaries; snapshot schema v28. This does not approve the final game's fare policy. |

| DEC-038 | Standing delegation of autonomous decision authority to the project agent. The agent may independently choose and revise technical architecture, engine, bounded design semantics, implementation scope, priorities and release-readiness decisions within the approved project goals; no further owner approval is required for internal project decisions. | APPROVED | Explicit owner instruction in the project conversation (2026-12-21). The agent must record rationale, alternatives, risks, reversibility and validation in this log. Hard limits remain: €0 spending, no paid dependencies/services, no credentials or private data exposure, no fabricated physical-device evidence, and no external/legal commitment or store publication requiring account-holder action. |

| DEC-039 | Zero-spend execution policy: no paid assets, tools, services, plugins, APIs or subscriptions are authorized. Do not pause to request approval; choose a free alternative or record the limitation. | APPROVED | Clarifies DEC-019 and supersedes only the approval-request mechanism in DEC-028; the €0 spending constraint remains absolute. |
| DEC-040 | Bound the first NPC claim domain to workplace attendance: `present_at_workplace(person_id, workplace_building_id)`, with stable existing entity IDs, namespace `npc.workplace_attendance/v1`, explicit half-open UTC validity interval, assertion polarity stored separately, unique assertion identity and explicit typed event links. No fuzzy aliases, generic incident inference, NLP, adjudication, confidence scoring, behavior changes or schema migration in v1. | APPROVED | Agent decision under standing owner delegation DEC-038. Narrow, deterministic, directly testable against existing person/building identities and world-clock event timestamps; reversible as an additive read-only domain contract. Runtime implementation remains the next task. |
| DEC-041 | Implement the DEC-040 workplace-attendance contract as immutable typed claim/assertion values with canonical SHA-256 identities, world-validated entity/event references, and no mutation or persistence side effects. Keep assertion source account optional and explicit; keep event links typed; do not create generic incident identity. | APPROVED | Agent decision under DEC-038. A versioned canonical JSON digest is deterministic, inspectable and independent of display names; claim identity excludes assertion polarity while assertion identity includes polarity, source account, recorded-at time and sorted explicit event links. The factories validate stable person/building/event IDs against the current World and return immutable values. Persisting via snapshot/schema expansion was rejected because v28 compatibility is a hard constraint; emitting claim events was rejected because it would change event history and NPC memory semantics. The additive factory contract is reversible and introduces no dependencies. Runtime state is not persisted; persistence requires a separately justified design/migration. |
| DEC-042 | Add a read-only, typed acquisition-provenance projection over existing NPC memory events. Preserve observer, account author, recipient, channel, source references and relay lineage as separate dimensions; fail closed on missing, stale, dangling or cyclic records. | APPROVED | Agent decision under DEC-038, following DEC-040/041 and document 75. A detached derived DTO is safer than writing new provenance into historical events or migrating schema v28. The projection recognises only explicit npc.memory_observed, npc.memory_shared, npc.memory_inferred and npc.memory_contested records. Co-location remains only a recorded co-location fact, never proof of sensory perception or comprehension. A relay path is complete only when each stored hop and source snapshot validates; missing legacy lineage remains unknown and malformed/dangling lineage incomplete. Inference and contestation expose their explicit source event sets without pretending they are linear relay paths. Unknown event kinds never gain observer/account identity from coincidental payload fields or participants. No event, memory, behaviour or snapshot is mutated; schema v28 remains unchanged. Dependency classification is a separate next task. |
| DEC-043 | Implement a bounded, read-only, claim-relative evidence-dependency assessment with separate causal-root, direct-observer and information-path dimensions; incident and instrument/channel remain unknown without authoritative IDs. | APPROVED | Agent decision under DEC-038 and document 75. Shared explicit identity proves dependency for that dimension; disjoint IDs prove independence only when both dimension-specific provenance graphs are complete. Different observers of one recorded occurrence may be independent observers while remaining dependent on the same causal root. Relay authors and inference authors are not silently reclassified as direct observers. Generic cause/channel strings, timestamps and different IDs do not invent incident or instrument identity. No aggregate score, truth adjudication, reliability calibration, confidence update, persistence or behaviour change. |
| DEC-044 | Adopt risk-based verification and a two-speed CI strategy: targeted checks for localized changes, full cross-platform matrix for high-risk milestones, weekly and manual gates. | APPROVED | Explicit owner preference recorded in this session. Running all 10 CPython × OS jobs after every documentation or localized test edit wastes time without proportional evidence. A deterministic changed-path selector plus push-time Ubuntu/Windows targeted validation preserves rapid feedback; the full matrix still runs automatically for core simulation/persistence/provenance/validator/CI changes, weekly and on demand. The selector fails safe to all test groups for unknown Python paths. No test result may be inferred or claimed without execution; full exact-SHA verification remains mandatory before high-risk milestone promotion and release. |
