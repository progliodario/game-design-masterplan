# Requirements Register / Registro requisiti

**Status convention:** OPEN, PROPOSED, APPROVED, IN PROGRESS, IMPLEMENTED, VERIFIED, DEFERRED, REJECTED.  
Requirements marked APPROVED below reflect an explicit user preference, not proof of implementation.

## 1. Product and experience

| ID | Requirement | Acceptance direction | Status |
|---|---|---|---|
| REQ-PROD-001 | Open-world life simulation | No mandatory main story; player-defined goals are viable. | APPROVED |
| REQ-PROD-002 | Contemporary setting | Modern technology, institutions and social context. | APPROVED |
| REQ-PROD-003 | Earth-inspired world | Multiple climates, environments and settlement types. | APPROVED |
| REQ-PROD-004 | Very large world | Streamed regions; travel options scale with distance. | APPROVED |
| REQ-PROD-005 | Seamless experience | Region transitions do not present avoidable loading interruptions during ordinary travel. | APPROVED |
| REQ-PROD-006 | High freedom | Player can attempt contextual actions beyond mission scripts; simulation evaluates feasibility. | APPROVED |
| REQ-PROD-007 | Persistent consequences | Major actions alter persistent world, character, social or institutional state. | APPROVED |
| REQ-PROD-008 | No moralizing score | Consequences arise from systems; no mandatory universal good/evil rating. | APPROVED |
| REQ-PROD-009 | Realism | Credible rules and feedback; exact depth is configured per system. | APPROVED |
| REQ-PROD-010 | No literal infinite-content promise | Use emergent combinations and modular expansion; document finite scope honestly. | APPROVED |

## 2. World and simulation

| ID | Requirement | Acceptance direction | Status |
|---|---|---|---|
| REQ-WORLD-001 | Modern open world | At least one dense, explorable vertical-slice region. | APPROVED |
| REQ-WORLD-002 | Varied geography | Urban, suburban, rural and natural environments in the planned world. | APPROVED |
| REQ-WORLD-003 | Explorable interiors | Important buildings have functional interiors; private access follows world rules. | APPROVED |
| REQ-WORLD-004 | Dynamic weather | Weather state changes over time and affects selected systems. | APPROVED |
| REQ-WORLD-005 | Time progression | Day/night system required; exact time scale OPEN. | APPROVED |
| REQ-WORLD-006 | World impact | Actions can create small or major effects according to a causal impact model. | APPROVED |
| REQ-WORLD-007 | Multiple travel methods | Travel is not restricted to walking; vehicle list is OPEN. | APPROVED |
| REQ-WORLD-008 | Procedural or modular expansion | Expand regions without making authored quality unmanageable. | PROPOSED |

## 3. Player and NPCs

| ID | Requirement | Acceptance direction | Status |
|---|---|---|---|
| REQ-CHAR-001 | Full protagonist customization | Character editor covers an extensive set of visual traits; exact field list OPEN. | APPROVED |
| REQ-CHAR-002 | Multiple camera modes | Switchable views during play; exact list OPEN. | APPROVED |
| REQ-NPC-001 | Autonomous inhabitants | NPCs maintain goals, schedules and state without direct player control. | APPROVED |
| REQ-NPC-002 | Persistent NPC identity | Important NPCs retain identity, relationships, memories and state across save/load. | APPROVED |
| REQ-NPC-003 | Causal events | Events that appear random should have underlying state, needs, triggers or controlled stochastic causes. | APPROVED |
| REQ-NPC-004 | Simulation LOD | Distant agents use cheaper simulation while preserving continuity. | PROPOSED |
| REQ-NPC-005 | Distinct behaviour | NPCs vary by traits, needs, history and context rather than identical loops. | APPROVED |

## 4. Content and tone

| ID | Requirement | Acceptance direction | Status |
|---|---|---|---|
| REQ-CONT-001 | Mature tone | Adult themes are part of the design. | APPROVED |
| REQ-CONT-002 | Sensuality | More present than neutral everyday-life baseline; explicitness level OPEN. | APPROVED |
| REQ-CONT-003 | Non-moralizing systems | Do not use preachy narration as a substitute for simulation. | APPROVED |
| REQ-CONT-004 | Adult sexual content safeguards | Sexual content involves adults and consent; non-consensual sexual crimes are not eroticized or depicted explicitly. | APPROVED |
| REQ-CONT-005 | Lawful and unlawful actions | The fictional world can model legal and illegal attempts with systemic consequences. | APPROVED |

## 5. Presentation and audio

| ID | Requirement | Acceptance direction | Status |
|---|---|---|---|
| REQ-VIS-001 | 3D preferred | Prototype high-fidelity 3D before considering a different dimensional presentation. | APPROVED |
| REQ-VIS-002 | High detail | Define asset quality tiers and measurable budgets. | APPROVED |
| REQ-VIS-003 | Broad animation coverage | Core interactions receive contextual animations; catalogue expands by priority. | APPROVED |
| REQ-AUD-001 | Realistic SFX | Major actions and environments have appropriate sound feedback. | APPROVED |
| REQ-AUD-002 | Ambient sound | Layered environmental audio reacts to place and weather. | APPROVED |

## 6. Platforms and performance

| ID | Requirement | Acceptance direction | Status |
|---|---|---|---|
| REQ-PLAT-001 | Windows | Build and test a Windows target. | APPROVED |
| REQ-PLAT-002 | Android | Build and test an Android target. | APPROVED |
| REQ-PLAT-003 | Other platforms | Keep future portability in mind; do not expand initial scope without approval. | PROPOSED |
| REQ-PERF-001 | 1080p/60 fps target | Sustained 60 fps on defined Windows and Android reference devices; exact device profiles OPEN. | APPROVED |
| REQ-PERF-002 | Scalable quality | Lower graphics and simulation tiers for less capable devices. | PROPOSED |
| REQ-PERF-003 | Profiling first | Performance measured on real targets throughout production. | APPROVED |

## 7. Mode, persistence and cost

| ID | Requirement | Acceptance direction | Status |
|---|---|---|---|
| REQ-MODE-001 | Single-player first | Initial design and first release are single-player. | APPROVED |
| REQ-MODE-002 | Future multiplayer possibility | Preserve modular boundaries where inexpensive; multiplayer deferred. | DEFERRED |
| REQ-SAVE-001 | Periodic autosave | Configurable interval and event-triggered safe points. | APPROVED |
| REQ-SAVE-002 | Multiple manual saves | Multiple named/numbered slots. | APPROVED |
| REQ-SAVE-003 | Save integrity | Atomic writes, backup, migration and corruption tests. | PROPOSED |
| REQ-COST-001 | €0 spending target | No paid service, asset or subscription is authorized; use a free alternative or document the limitation. Do not request approval to spend. | APPROVED |
| REQ-COST-002 | Free/open tools preferred | Engine and tool choice considers license, capability and maintenance. | PROPOSED |

## 8. Documentation and governance

| ID | Requirement | Acceptance direction | Status |
|---|---|---|---|
| REQ-DOC-001 | Italian documentation | Detailed, maintained source of truth. | APPROVED |
| REQ-DOC-002 | English documentation | Equivalent technical and design coverage. | APPROVED |
| REQ-GOV-001 | Traceability | Every major design feature maps to a requirement, decision and test. | APPROVED |
| REQ-GOV-002 | Governance and delegated decision authority | The owner's explicit requirements and Q01–Q40 define the product baseline. Internal technical, architectural, creative and prioritization decisions within DEC-038 may be adopted autonomously by the agent when rationale, alternatives, risks, reversibility and validation are recorded. Decisions outside that delegation and external account/legal/store actions remain owner-controlled. | APPROVED |
| REQ-GOV-003 | Quality process | Roadmap includes prototyping, automated tests, profiling and regression. | APPROVED |

DEC-038 is the standing governance rule for internal decisions. This requirement preserves the owner's product baseline and external authority; it does not create an approval gate for choices already delegated to the agent.

## 9. Unresolved measurable criteria

The following cannot be locked until more information is available:
- Windows minimum/recommended hardware.
- Android minimum/recommended device and GPU.
- World dimensions, population and number of regions.
- NPC count at each simulation level.
- Time acceleration ratio.
- Autosave interval and retention policy.
- Frame-time, memory, storage and thermal budgets.
- Detailed animation coverage and audio language.


## 10. Expanded relationship, family, occupation and adult-content requirements

| ID | Requirement | Acceptance direction | Status |
|---|---|---|---|
| REQ-REL-006 | Broad relationship types | Support platonic, casual, romantic, consensually non-exclusive, family, professional, neighbour, online, caregiving, mentorship, collaborative and rival bonds. | APPROVED |
| REQ-REL-007 | Multi-dimensional relationships | Relationships can overlap, be asymmetric, evolve and preserve distinct expectations/boundaries. | APPROVED |
| REQ-FAM-001 | Diverse family structures | Support single-parent, blended, extended, multigenerational, adoptive, chosen and multiple-parent family structures. | APPROVED |
| REQ-FAM-002 | Family-choice neutrality | No family structure is treated as inherently superior; remaining single or childfree is not penalized. | APPROVED |
| REQ-FAM-003 | Family lifecycle | Model kinship, caregiving, birth, growth, guardianship, adoption, separation and succession incrementally. | APPROVED |
| REQ-JOB-001 | Very broad occupation catalogue | Long-term target is hundreds of occupations and specializations across a wide range of sectors. | APPROVED |
| REQ-JOB-002 | Career variety | Support employee, self-employed, casual and business-owner paths with career progression. | APPROVED |
| REQ-JOB-003 | Tiered job simulation | Deeply simulate selected roles and use credible abstractions for others; catalogue remains data-driven and extensible. | APPROVED |
| REQ-CONT-006 | Contextual intimacy spaces | Consensual adult affection/intimacy may occur in public or private contexts according to world and venue rules; no blanket privacy requirement. | APPROVED |
| REQ-CONT-007 | Contextual social/legal response | NPC and institutional reactions to public/private intimacy derive from context and local rules, not a universal morality meter. | APPROVED |
| REQ-PLAT-004 | POCO F7 Android benchmark | Use Xiaomi POCO F7 as first Android reference device; profile sustained performance, thermal behaviour, memory and touch. | APPROVED |
| REQ-PERF-004 | Android device-tier validation | POCO F7 is the initial high-capability reference, not the minimum Android target; broader device support requires lower quality tiers and separate testing. | PROPOSED |

## 11. Measurable acceptance tests to add during prototyping

- Relationship tests: create and maintain overlapping bonds; verify asymmetry, boundaries, changing status and save/load persistence.
- Family tests: create multiple family graph shapes; verify kinship, guardianship, caregiving, succession and childfree player paths.
- Occupation tests: load job definitions from data; validate a wide sector taxonomy, specializations, qualifications and career transitions without code changes per job.
- Context tests: verify that the same consensual adult behaviour can receive different reactions according to venue, local rules, visibility and NPC knowledge, without a universal morality score.
- POCO F7 tests: sustained 60 fps target evaluation, frame-time percentiles, CPU/GPU time, memory, temperature, thermal throttling, battery and touch responsiveness.


## 12. Public transport fare products — reference prototype proposal

| ID | Requirement | Acceptance direction | Status |
|---|---|---|---|
| REQ-TRANSIT-001 | Time-limited, mode-scoped fare passes | A pass is bound to one owner and issuing operator, covers selected public transport modes on that operator's lines, charges at purchase and waives a boarding fare only when valid at the scheduled boarding time. Transfers and scheduled NPC commutes must re-evaluate validity at each boarding; activation is inclusive and expiry exclusive; pass state must survive save/load and schema migration. | PROPOSED |

This requirement is proposed for the eventual game. The Python reference prototype implements the described baseline, but the owner has not approved final ticketing policy. Zones, fare caps, calendar products, concessions and multi-operator settlement remain OPEN.
