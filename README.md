# LIFE SIMULATION WORLD — Masterplan

> Working title only. Il nome definitivo non è stato scelto.

A large-scale, modern, realistic, single-player open-world life simulator. The player chooses their own life, goals, relationships, work, home, travel, risks and priorities. The world continues to exist and react through systemic rules and autonomous inhabitants.

Un simulatore di vita open world moderno, realistico e di enormi dimensioni. Il giocatore sceglie la propria vita, i propri obiettivi, relazioni, lavoro, casa, spostamenti, rischi e priorità. Il mondo continua a esistere e reagire attraverso regole sistemiche e abitanti autonomi.

## Current status / Stato attuale

- **Vision / Visione:** initial direction captured from the creator's answers on 2026-12-19.
- **Design maturity / Maturità:** extensive design baseline, engine-independent Python reference and a first Godot 4.8 production project bootstrap. A reproducible unsigned Windows development build with bundled Python sidecar is verified; the integrated vertical slice is not yet complete.
- **Game engine / Motore:** Godot 4.8-stable Standard/GDScript provisionally selected under DEC-047 for the first production increment. Unreal Engine 5.9 remains a comparative alternative; physical and comparative benchmark gates remain open.
- **Primary platforms / Piattaforme principali:** Windows and Android.
- **Mode / Modalità:** single-player first; multiplayer is a future possibility, not part of the initial release scope.
- **Cost policy / Politica dei costi:** €0 spending target. Prefer free tools, original or permissively licensed assets, local builds and no mandatory paid online services.
- **Autonomy / Autonomia:** DEC-038 delegates internal technical and production decisions to the agent. New sessions must continue from repository state without asking the owner to repeat the goal or approve internal choices.

## Permanent development priority / Priorità permanente di sviluppo

**Production-first:** the real playable game is the primary deliverable. The Python reference simulation is already a substantial, tested support model; do not expand it unless a concrete gameplay requirement is blocked. Every session should prioritize production-engine code, a running scene/build and visible gameplay. The first Godot 4.8 project lives in production/godot/; its headless gameplay smoke must pass before any vertical-slice claim. Batch related features into coherent increments. Use focused tests and gameplay smoke builds; reserve the full reference matrix for high-risk reference changes and major gates. Physical device benchmarks qualify the engine and release but do not block a provisional reversible engine choice or independent gameplay implementation.

**Production-first:** il videogioco realmente giocabile è il prodotto principale. Il prototipo Python è già un supporto consistente e testato: non ampliarlo se non blocca un requisito concreto del gameplay. Ogni sessione deve privilegiare codice del motore, scena/build avviabile e funzionalità visibili. Raggruppare funzionalità correlate in incrementi coerenti. Usare test mirati e smoke test di gameplay; la matrice completa resta per modifiche reference ad alto rischio e gate importanti. I benchmark fisici qualificano motore e release, ma non bloccano una scelta provvisoria reversibile né lo sviluppo indipendente.

## Continue from the repository / Riprendere il progetto

**New chat or contributor?** Start with [SESSION_START.md](SESSION_START.md), the compact generated brief, then read [AGENTS.md](AGENTS.md) and [project-state.json](project-state.json). Copy [NEW_CHAT_PROMPT.md](NEW_CHAT_PROMPT.md) into a new conversation. [ROADMAP_TO_COMPLETION.md](ROADMAP_TO_COMPLETION.md) is the canonical ordered path to release 1.0. [CONTINUATION.md](CONTINUATION.md) is a short handoff and should be opened only when needed. The snapshot is regenerated and checked by CI.

**Nuova chat o nuovo collaboratore?** Partire da [SESSION_START.md](SESSION_START.md), poi leggere [AGENTS.md](AGENTS.md) e [project-state.json](project-state.json). Incollare [NEW_CHAT_PROMPT.md](NEW_CHAT_PROMPT.md) in una nuova chat. [ROADMAP_TO_COMPLETION.md](ROADMAP_TO_COMPLETION.md) stabilisce l'ordine dei lavori fino alla release 1.0. [CONTINUATION.md](CONTINUATION.md) è un handoff breve da aprire solo quando serve. Lo snapshot è rigenerato e verificato dalla CI.

## Read first / Da leggere prima

Fast path / Avvio rapido: [SESSION_START.md](SESSION_START.md) → [AGENTS.md](AGENTS.md) → [project-state.json](project-state.json). Approfondire i documenti seguenti soltanto per il task scelto.

1. [Italian masterplan](docs/01_MASTERPLAN_IT.md)
2. [English masterplan](docs/02_MASTERPLAN_EN.md)
3. [Questionnaire progress and recorded answers](docs/03_QUESTIONNAIRE_PROGRESS.md)
4. [Next questionnaire — Italian](docs/04_NEXT_QUESTIONNAIRE_IT.md)
5. [Accepted questionnaire baseline Q01–Q40](docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md)
6. [Requirements](docs/05_REQUIREMENTS.md)
7. [Decision log](docs/06_DECISION_LOG.md)
8. [Technical architecture proposal](docs/07_TECHNICAL_ARCHITECTURE.md)
9. [Roadmap](docs/08_ROADMAP.md)
10. [Quality and test strategy](docs/09_QUALITY_AND_TEST_STRATEGY.md)
11. [Content and simulation principles](docs/10_CONTENT_AND_SIMULATION_PRINCIPLES.md)
12. [References](docs/11_TECHNICAL_REFERENCES.md)
13. [Vertical slice specification / Specifica della vertical slice](docs/13_VERTICAL_SLICE_SPEC.md)
14. [Simulation systems design / Progettazione dei sistemi di simulazione](docs/14_SIMULATION_SYSTEMS.md)
15. [Hardware tiers and performance budgets / Fasce hardware e budget prestazionali](docs/15_HARDWARE_AND_PERFORMANCE_TIERS.md)
16. [Character creation and progression](docs/16_CHARACTER_CREATION_AND_PROGRESSION.md)
17. [Occupations and careers](docs/17_OCCUPATIONS_AND_CAREERS.md)
18. [Buildings, interiors and interactions](docs/18_BUILDINGS_INTERIORS_AND_INTERACTIONS.md)
19. [NPC personality, schedules and memory](docs/19_NPC_PERSONALITY_SCHEDULES_AND_MEMORY.md)
20. [Content production pipeline](docs/20_CONTENT_PRODUCTION_PIPELINE.md)
21. [Relationships, family and life stages](docs/21_RELATIONSHIPS_FAMILY_AND_LIFE_STAGES.md)
22. [Economy, money and property](docs/22_ECONOMY_MONEY_AND_PROPERTY.md)
23. [Transport, weather and environment](docs/23_TRANSPORT_WEATHER_AND_ENVIRONMENT.md)
24. [UI, input and accessibility](docs/24_UI_INPUT_AND_ACCESSIBILITY.md)
25. [Save data and world persistence](docs/25_SAVE_DATA_AND_WORLD_PERSISTENCE.md)
26. [Interaction verb catalogue](docs/26_INTERACTION_VERB_CATALOGUE.md)
27. [World regions and generation](docs/27_WORLD_REGIONS_AND_GENERATION.md)
28. [Implementation backlog](docs/28_IMPLEMENTATION_BACKLOG.md)
29. [Validation matrix](docs/29_VALIDATION_MATRIX.md)
30. [Needs and daily life balancing](docs/30_NEEDS_AND_DAILY_LIFE_BALANCING.md)
31. [Daily schedules and autonomy](docs/31_DAILY_SCHEDULES_AND_AUTONOMY.md)
32. [Social interaction and dialogue](docs/32_SOCIAL_INTERACTION_AND_DIALOGUE.md)
33. [Animation, audio and presentation](docs/33_ANIMATION_AUDIO_AND_PRESENTATION.md)
34. [Engine evaluation and technical spikes](docs/34_ENGINE_EVALUATION_AND_TECHNICAL_SPIKES.md)
35. [Access permissions and object interactions](docs/35_ACCESS_PERMISSIONS_AND_OBJECT_INTERACTIONS.md)
36. [Reference prototype test report](docs/36_REFERENCE_PROTOTYPE_TEST_REPORT.md)
37. [Route graph and travel simulation](docs/37_ROUTE_GRAPH_AND_TRAVEL_SIMULATION.md)
38. [District scenario implementation](docs/38_DISTRICT_SCENARIO_IMPLEMENTATION.md)
39. [Work tasks and skill progression](docs/39_WORK_TASKS_AND_SKILL_PROGRESSION.md)
40. [Business operations and local services](docs/40_BUSINESS_OPERATIONS_AND_LOCAL_SERVICES.md)
41. [Simulation observability and debug tools](docs/41_SIMULATION_OBSERVABILITY_AND_DEBUG_TOOLS.md)
42. [Work task lifecycle](docs/42_WORK_TASK_LIFECYCLE.md)
43. [NPC commutes and arrival-time schedules](docs/43_NPC_COMMUTE_AND_ARRIVAL_SCHEDULES.md)
44. [Weather and route conditions](docs/44_WEATHER_AND_ROUTE_CONDITIONS.md)
45. [Weather forecasts and scheduled transitions](docs/45_WEATHER_FORECASTS_AND_TRANSITIONS.md)
46. [Business economy and commerce](docs/46_BUSINESS_ECONOMY_AND_COMMERCE.md)
47. [Business services and service orders](docs/47_BUSINESS_SERVICES_AND_SERVICE_ORDERS.md)
48. [Supply chain and automatic restocking](docs/48_SUPPLY_CHAIN_AND_AUTOMATIC_RESTOCK.md)
49. [Personal inventory and consumable products](docs/49_PERSONAL_INVENTORY_AND_CONSUMABLES.md)
50. [Carrying capacity and person-to-person item transfers](docs/50_CARRYING_CAPACITY_AND_ITEM_TRANSFERS.md)
51. [Storage containers and access permissions](docs/51_STORAGE_CONTAINERS_AND_ACCESS.md)
52. [Housing leases and recurring rent](docs/52_HOUSING_LEASES_AND_RECURRING_RENT.md)
53. [Utility metering and monthly bills](docs/53_UTILITY_METERING_AND_MONTHLY_BILLS.md)
54. [Household appliances and utility consumption](docs/54_HOUSEHOLD_APPLIANCES_AND_UTILITY_CONSUMPTION.md)
55. [Households and shared finances](docs/55_HOUSEHOLDS_AND_SHARED_FINANCES.md)
56. [Save slots, autosave and recovery](docs/56_SAVE_SLOTS_AUTOSAVE_AND_RECOVERY.md)
57. [Need-driven autonomous NPC activities](docs/57_NEED_DRIVEN_NPC_AUTONOMY.md)
58. [Social interactions and relationship changes](docs/58_SOCIAL_INTERACTIONS_AND_RELATIONSHIP_CHANGES.md)
59. [Age, life stages and family links](docs/59_AGE_LIFE_STAGES_AND_FAMILY_LINKS.md)
60. [Adult consent and intimate interaction boundaries](docs/60_ADULT_CONSENT_AND_INTIMATE_INTERACTIONS.md)
61. [Trespass detection and legal incidents](docs/61_TRESPASS_DETECTION_AND_LEGAL_INCIDENTS.md)
62. [Motor vehicles, fuel and refueling](docs/62_MOTOR_VEHICLES_FUEL_AND_REFUELING.md)
63. [Road closures and dynamic route availability](docs/63_ROAD_CLOSURES_AND_DYNAMIC_ROUTE_AVAILABILITY.md)
64. [Vehicle wear, maintenance and repairs](docs/64_VEHICLE_WEAR_MAINTENANCE_AND_REPAIRS.md)
65. [Hourly traffic profiles and rush-hour routing](docs/65_HOURLY_TRAFFIC_PROFILES_AND_RUSH_HOUR_ROUTING.md)
66. [Scheduled public transport and fare simulation](docs/66_SCHEDULED_PUBLIC_TRANSPORT_AND_FARES.md)
67. [Multi-line public transport connections and transfers](docs/67_MULTI_LINE_TRANSIT_CONNECTIONS_AND_TRANSFERS.md)
68. [First- and last-mile walking access to transit](docs/68_FIRST_LAST_MILE_TRANSIT_ACCESS.md)
69. [NPC scheduled public transport commutes](docs/69_NPC_SCHEDULED_PUBLIC_TRANSPORT_COMMUTES.md)
70. [Arrival-deadline transit planning for NPCs](docs/70_NPC_TRANSIT_ARRIVAL_DEADLINE_PLANNING.md)
71. [Public transport service closures and restoration](docs/71_PUBLIC_TRANSPORT_SERVICE_CLOSURES.md)
72. [Time-limited public transport fare passes](docs/72_TIME_LIMITED_PUBLIC_TRANSPORT_PASSES.md)
73. [Engine benchmark execution plan](docs/73_ENGINE_BENCHMARK_EXECUTION_PLAN.md)
74. [Engine simulation bridge contract / Contratto del bridge di simulazione](docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md)
75. [NPC evidence independence and source reliability](docs/75_NPC_EVIDENCE_INDEPENDENCE_AND_SOURCE_RELIABILITY.md)
76. [NPC claim identity and incident-link semantics](docs/76_NPC_CLAIM_IDENTITY_AND_INCIDENT_LINK_SEMANTICS.md)

## Status vocabulary

- **OPEN:** not decided.
- **PROPOSED:** recommended, awaiting owner approval or prototype evidence.
- **APPROVED:** explicitly accepted by the owner.
- **IN PROGRESS:** currently being worked on.
- **IMPLEMENTED:** present in the project.
- **VERIFIED:** tested against stated acceptance criteria.
- **DEFERRED:** intentionally postponed.
- **REJECTED:** explicitly ruled out.

## Non-negotiable project rules

1. Never silently turn a proposal into an approved creative decision.
2. Keep the Italian and English documentation aligned.
3. Every important feature must have a requirement ID, a measurable acceptance criterion, and a test.
4. No paid asset, subscription, plugin, cloud API or external service without explicit approval.
5. Protect performance and save integrity from the beginning; do not bolt them on at the end.
6. Build a playable vertical slice before scaling the world.
7. Be precise about limits: no finite game can literally contain every possible real-world action or model every detail of Earth. The design target is an extensible simulation with many interacting systems and emergent outcomes.

## Executable reference prototype / Prototipo di simulazione eseguibile

An engine-independent Python reference kernel is available in [prototype/reference_sim](prototype/reference_sim/README.md). It is a logic-validation tool only: it is not the playable game, does not select the engine and contains no graphics. Its unit tests cover identity, time, event causality, directed relationships, transactions, persistence, route travel, access control and the work-task lifecycle.

The reference kernel now includes a deterministic sample district scenario with residents, homes, workplaces, jobs, schedules and asymmetric social links. Run it and the test suite using the instructions in the prototype README.

## Current executable status

**576 test cases in the current suite; CI expects 576 Ubuntu passes and 575 Windows passes plus one platform-appropriate skip**. The source inventory is 511 kernel/bridge/domain, 43 SaveStore and 22 scenario tests. Nine loopback SimulationBridge transport regressions passed in fast targeted validation #60 on Ubuntu and Windows (510 kernel tests per OS); the exported Windows game also passed its own bundled-sidecar startup/handshake/graceful-shutdown smoke in Godot workflow #18. The new standalone shutdown unit test is in the 576-test source inventory but has not yet been included in a full kernel run; the last complete 10-job full-matrix baseline remains 566 tests. It includes 24 DEC-045 contextual source-reliability regressions. The latest exact-SHA verified baseline is CI [#635](https://github.com/progliodario/game-design-masterplan/actions/runs/51497274563) and CodeQL [#465](https://github.com/progliodario/game-design-masterplan/actions/runs/51497274681) on `0c27720ae58099f250400fa07a403a51d2bba09b`: Ubuntu 566 passed; Windows 565 passed plus one intentional case-insensitive-filesystem skip, across all 10 CPython 3.11–3.15 × Ubuntu/Windows jobs. CodeQL completed Python and GitHub Actions analysis on the same SHA; this does not assert zero alerts or completed alert triage. The SaveStore qualification harness ran on ephemeral CI temporary volumes in CI #635 (Ubuntu 43 passed; Windows 42 passed plus one intentional skip); this is process-level CI evidence, not physical power-loss or target-device qualification. Fast targeted validation [#32](https://github.com/progliodario/game-design-masterplan/actions/runs/51497274758) passed 27 script tests and 501 kernel tests on both Ubuntu and Windows.

## First implementation milestone

A small but dense, original test district in which the player can move, enter public and private spaces, meet persistent NPCs, work or earn money, form relationships, use transport, experience a day/night and weather cycle, save and reload, and observe consequences. This is a technical and systemic proof, not a reduction of the intended final world.

## Content provenance and licensing

The [content catalogue](content/README.md) defines a versioned provenance and license manifest with a dependency-free validator. It is intentionally empty until real content is authored or imported; an empty catalogue is not evidence that any asset is approved.

## Engine evaluation and benchmark evidence

The engine decision remains open until comparable packaged builds have been measured on the Windows and Android target profiles. The procedure, fixed workload, mandatory gates and approval rules are defined in the numbered engine benchmark execution plan.

Use the [benchmark evidence guide](benchmarks/README.md) and [standard benchmark report template](benchmarks/REPORT_TEMPLATE.md) for every measured run. No engine benchmark result or final engine selection is currently claimed.


The engine-neutral SimulationBridge also exposes `read_activity_plan(person_id)`, a locked, detached read-only explanation of the NPC activity planner for future host diagnostics. It does not start actions or mutate simulation state. NPC knowledge includes explicit evidence-linked inference hypotheses via `infer_memory`; source provenance is retained and hypotheses can be communicated without being promoted to facts. Automatic reasoning and confidence calibration remain future work.


NPC knowledge now includes explicit inference hypotheses and counter-evidence records. Contested knowledge preserves both evidence sides, remains unresolved until further rules exist, and can be communicated without promoting either account to fact.


Social retellings preserve a stable source lineage and are bounded to eight transmissions. Repeated retellings remain traceable to their original root and are not represented as independent evidence.

## NPC acquisition provenance (DEC-042)

The reference kernel exposes a read-only, detached acquisition-provenance projection for explicitly recorded observations, in-person memory relays, evidence-linked inferences and unresolved contestations. Observer, account author, recipient, channel, source-event references and relay lineage remain distinct. Missing historical metadata stays unknown; stale, dangling or malformed paths are incomplete. Co-location is not treated as proof of sight, hearing, attention or comprehension. The projection does not judge truth or independence and does not mutate schema-v28 saves, event history or NPC behaviour.


## Production game bootstrap / Bootstrap del videogioco reale

The production project is at production/godot/. It uses Godot 4.8 Standard/GDScript, a procedural starter district, a controllable third-person character, contextual home interactions, one waypoint NPC, HUD/pause and a prototype save/load flow. The dedicated Godot workflow verifies Linux/Windows gameplay, SimulationBridge transport, Windows export, bundled CPython 3.14.11 and game-owned sidecar launch/handshake/shutdown. The Windows ZIP is a verified unsigned development build, not a finished vertical slice or a signed public release; manual GUI and Android/device qualification remain open.


## Android build and device testing

Android packaging, plugin AAR compilation and actual device runtime are separate gates. The current integrated Gradle APK still requires a successful exact-commit build; do not install an older offline artifact as the integrated game. See [Android device test checklist](docs/ANDROID_DEVICE_TEST_CHECKLIST.md) and the authoritative current handoff at the top of [CONTINUATION.md](CONTINUATION.md). New sessions must start with [SESSION_START.md](SESSION_START.md), [AGENTS.md](AGENTS.md) and [project-state.json](project-state.json), then verify live GitHub CI on the exact HEAD.
