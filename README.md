# LIFE SIMULATION WORLD

**Un simulatore di vita 3D open world moderno, realistico e molto ampio.** Il giocatore costruisce liberamente la propria vita; NPC, luoghi, economia, relazioni e ambiente continuano a evolversi autonomamente.

> Working title. Il titolo definitivo non è stato deciso. La visione completa e la mappa di progetto sono in [PROJECT_COMPASS.md](PROJECT_COMPASS.md).

## Inizia da qui

- [PROJECT_COMPASS.md](PROJECT_COMPASS.md) — visione finale, confini tra visione/slice/release 1.0, architettura, stato e mappa di tutte le fonti.
- [SESSION_START.md](SESSION_START.md) — handoff operativo compatto, generato.
- [AGENTS.md](AGENTS.md) — regole permanenti per agenti e collaboratori.
- [project-state.json](project-state.json) — stato strutturato, prove, priorità e limiti.
- [ROADMAP_TO_COMPLETION.md](ROADMAP_TO_COMPLETION.md) — sequenza vincolante verso la release 1.0.
- [CONTINUATION.md](CONTINUATION.md) — prossimo task e limiti aperti.
- [NEW_CHAT_PROMPT.md](NEW_CHAT_PROMPT.md) — prompt evergreen per nuove chat.

## Current executable status

- **Production project:** Godot 4.8 Standard/GDScript in `production/godot/`. Il prototipo 3D comprende distretto, casa/interior, movimento/camera, interazioni, HUD/touch, clock/day-night, NPC Luca kernel-backed e protagonista `player-protagonist` con bisogni, economia, Market e lavoro autorevoli.
- **Latest completed gameplay/build acceptance:** Godot workflow [#122](https://github.com/progliodario/game-design-masterplan/actions/runs/51925118401) è passato su SHA `e52b4d21de9ac530ef6e0c4ad70184bacd2f480b`: Linux gameplay/save-load/SimulationBridge smoke, Windows development export e Android arm64 debug APK. Il test salva e ricarica tramite le API pubbliche Godot durante un WorkTask attivo, verificando il ripristino a 30/60 minuti e saldo invariato. CPython runtime/AAR [#77](https://github.com/progliodario/game-design-masterplan/actions/runs/51925118443) è passato sullo stesso SHA.
- **Current HEAD:** `d66855c8abe21b72da2b82104e72f5a11a5dd696`. Fast [#235](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372101) passed on Ubuntu/Windows; CodeQL [#668](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372144) passed. Godot [#124](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372186) has Linux headless gameplay smoke and Windows export passed; Android arm64 APK is waiting for same-commit CPython AAR [#79](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372175).
- **Player architecture:** API revision 14 e UI Market supportano contratto assistente, WorkTask da 60 minuti, avanzamento, pausa/ripresa, submission e payroll exactly-once. Il kernel resta autorità di Person, needs, wallet, inventory e task. Il round-trip Godot di un task attivo è verificato su SHA e52b4d2. Il nuovo HEAD aggiunge staging del file host e finalizzazione dopo il salvataggio kernel; questo ultimo cambiamento è ancora in verifica con Godot #124.
- **Android device status:** runtime/AAR, export APK, avvio reale, comandi, persistenza e acceptance fisica sono gate distinti. I job CI provano build ed export, non un device playtest.
- **Reference simulation:** il sorgente contiene **584 test functions** (519 kernel/bridge/domain, 43 SaveStore, 22 scenari). La matrice completa [CI #655](https://github.com/progliodario/game-design-masterplan/actions/runs/51892861813) ha superato 584 test su tutti i 10 job CPython 3.11–3.15 × Ubuntu/Windows sullo SHA `a92db9c70f742677e7f65f4366d34cc32effb8c3` (Ubuntu 584; Windows 583 + uno skip intenzionale). CodeQL [#659](https://github.com/progliodario/game-design-masterplan/actions/runs/51892861842) e Fast [#226](https://github.com/progliodario/game-design-masterplan/actions/runs/51892861799) sono passati sullo stesso SHA. Questa baseline è distinta dai successivi commit Godot e non va presentata come suite full pass sul HEAD corrente.

**584 test cases in the current suite; CI expects 584 Ubuntu passes and 583 Windows passes plus one platform-appropriate skip.**

Source inventory: 519 kernel/bridge/domain, 43 SaveStore and 22 scenarios. Full matrix #655 verifies all 584 tests across ten CPython 3.11–3.15 × Ubuntu/Windows jobs on exact SHA `a92db9c70f742677e7f65f4366d34cc32effb8c3`. Fast #235 and CodeQL #668 passed on current HEAD `d66855c8abe21b72da2b82104e72f5a11a5dd696`. Godot #122 + Android CPython #77 passed on exact SHA `e52b4d21de9ac530ef6e0c4ad70184bacd2f480b`; Godot #124 Linux/Windows passed on current HEAD and Android APK is pending same-SHA AAR #79. Physical-device acceptance remains open.
## Ordine di lavoro

La sequenza corrente è: stabilizzare Godot import/smoke e Market → rendere il protagonista kernel-authoritative anche per lavoro/payroll → inventario/storage estesi → social/relazioni persistenti → giornata integrata → vertical slice → espansione mondo/sistemi → qualificazione e release 1.0. Vedere `docs/28_IMPLEMENTATION_BACKLOG.md` e `ROADMAP_TO_COMPLETION.md`.

## Build, test e contenuti

- Godot: [guida production](production/godot/README.md), workflow [.github/workflows/godot-game-smoke.yml](.github/workflows/godot-game-smoke.yml).
- Python reference: [README](prototype/reference_sim/README.md); test report: `docs/36_REFERENCE_PROTOTYPE_TEST_REPORT.md`.
- Bridge: `docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md`.
- Android: checklist device in `docs/ANDROID_DEVICE_TEST_CHECKLIST.md`; [workflow CPython/plugin](.github/workflows/android-python-runtime.yml).
- Asset: [content manifest](content/README.md) e [catalogo](content/manifest.json), attualmente vuoto.

## Documentazione di design

I documenti numerati sono specifiche di dettaglio. Non vanno letti tutti ad ogni sessione: partire da PROJECT_COMPASS, poi aprire il riferimento pertinente al task.

- [01 MASTERPLAN IT](docs/01_MASTERPLAN_IT.md)
- [02 MASTERPLAN EN](docs/02_MASTERPLAN_EN.md)
- [03 QUESTIONNAIRE PROGRESS](docs/03_QUESTIONNAIRE_PROGRESS.md)
- [04 NEXT QUESTIONNAIRE IT](docs/04_NEXT_QUESTIONNAIRE_IT.md)
- [05 REQUIREMENTS](docs/05_REQUIREMENTS.md)
- [06 DECISION LOG](docs/06_DECISION_LOG.md)
- [07 TECHNICAL ARCHITECTURE](docs/07_TECHNICAL_ARCHITECTURE.md)
- [08 ROADMAP](docs/08_ROADMAP.md)
- [09 QUALITY AND TEST STRATEGY](docs/09_QUALITY_AND_TEST_STRATEGY.md)
- [10 CONTENT AND SIMULATION PRINCIPLES](docs/10_CONTENT_AND_SIMULATION_PRINCIPLES.md)
- [11 TECHNICAL REFERENCES](docs/11_TECHNICAL_REFERENCES.md)
- [12 ACCEPTED QUESTIONNAIRE BASELINE](docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md)
- [13 VERTICAL SLICE SPEC](docs/13_VERTICAL_SLICE_SPEC.md)
- [14 SIMULATION SYSTEMS](docs/14_SIMULATION_SYSTEMS.md)
- [15 HARDWARE AND PERFORMANCE TIERS](docs/15_HARDWARE_AND_PERFORMANCE_TIERS.md)
- [16 CHARACTER CREATION AND PROGRESSION](docs/16_CHARACTER_CREATION_AND_PROGRESSION.md)
- [17 OCCUPATIONS AND CAREERS](docs/17_OCCUPATIONS_AND_CAREERS.md)
- [18 BUILDINGS INTERIORS AND INTERACTIONS](docs/18_BUILDINGS_INTERIORS_AND_INTERACTIONS.md)
- [19 NPC PERSONALITY SCHEDULES AND MEMORY](docs/19_NPC_PERSONALITY_SCHEDULES_AND_MEMORY.md)
- [20 CONTENT PRODUCTION PIPELINE](docs/20_CONTENT_PRODUCTION_PIPELINE.md)
- [21 RELATIONSHIPS FAMILY AND LIFE STAGES](docs/21_RELATIONSHIPS_FAMILY_AND_LIFE_STAGES.md)
- [22 ECONOMY MONEY AND PROPERTY](docs/22_ECONOMY_MONEY_AND_PROPERTY.md)
- [23 TRANSPORT WEATHER AND ENVIRONMENT](docs/23_TRANSPORT_WEATHER_AND_ENVIRONMENT.md)
- [24 UI INPUT AND ACCESSIBILITY](docs/24_UI_INPUT_AND_ACCESSIBILITY.md)
- [25 SAVE DATA AND WORLD PERSISTENCE](docs/25_SAVE_DATA_AND_WORLD_PERSISTENCE.md)
- [26 INTERACTION VERB CATALOGUE](docs/26_INTERACTION_VERB_CATALOGUE.md)
- [27 WORLD REGIONS AND GENERATION](docs/27_WORLD_REGIONS_AND_GENERATION.md)
- [28 IMPLEMENTATION BACKLOG](docs/28_IMPLEMENTATION_BACKLOG.md)
- [29 VALIDATION MATRIX](docs/29_VALIDATION_MATRIX.md)
- [30 NEEDS AND DAILY LIFE BALANCING](docs/30_NEEDS_AND_DAILY_LIFE_BALANCING.md)
- [31 DAILY SCHEDULES AND AUTONOMY](docs/31_DAILY_SCHEDULES_AND_AUTONOMY.md)
- [32 SOCIAL INTERACTION AND DIALOGUE](docs/32_SOCIAL_INTERACTION_AND_DIALOGUE.md)
- [33 ANIMATION AUDIO AND PRESENTATION](docs/33_ANIMATION_AUDIO_AND_PRESENTATION.md)
- [34 ENGINE EVALUATION AND TECHNICAL SPIKES](docs/34_ENGINE_EVALUATION_AND_TECHNICAL_SPIKES.md)
- [35 ACCESS PERMISSIONS AND OBJECT INTERACTIONS](docs/35_ACCESS_PERMISSIONS_AND_OBJECT_INTERACTIONS.md)
- [36 REFERENCE PROTOTYPE TEST REPORT](docs/36_REFERENCE_PROTOTYPE_TEST_REPORT.md)
- [37 ROUTE GRAPH AND TRAVEL SIMULATION](docs/37_ROUTE_GRAPH_AND_TRAVEL_SIMULATION.md)
- [38 DISTRICT SCENARIO IMPLEMENTATION](docs/38_DISTRICT_SCENARIO_IMPLEMENTATION.md)
- [39 WORK TASKS AND SKILL PROGRESSION](docs/39_WORK_TASKS_AND_SKILL_PROGRESSION.md)
- [40 BUSINESS OPERATIONS AND LOCAL SERVICES](docs/40_BUSINESS_OPERATIONS_AND_LOCAL_SERVICES.md)
- [41 SIMULATION OBSERVABILITY AND DEBUG TOOLS](docs/41_SIMULATION_OBSERVABILITY_AND_DEBUG_TOOLS.md)
- [42 WORK TASK LIFECYCLE](docs/42_WORK_TASK_LIFECYCLE.md)
- [43 NPC COMMUTE AND ARRIVAL SCHEDULES](docs/43_NPC_COMMUTE_AND_ARRIVAL_SCHEDULES.md)
- [44 WEATHER AND ROUTE CONDITIONS](docs/44_WEATHER_AND_ROUTE_CONDITIONS.md)
- [45 WEATHER FORECASTS AND TRANSITIONS](docs/45_WEATHER_FORECASTS_AND_TRANSITIONS.md)
- [46 BUSINESS ECONOMY AND COMMERCE](docs/46_BUSINESS_ECONOMY_AND_COMMERCE.md)
- [47 BUSINESS SERVICES AND SERVICE ORDERS](docs/47_BUSINESS_SERVICES_AND_SERVICE_ORDERS.md)
- [48 SUPPLY CHAIN AND AUTOMATIC RESTOCK](docs/48_SUPPLY_CHAIN_AND_AUTOMATIC_RESTOCK.md)
- [49 PERSONAL INVENTORY AND CONSUMABLES](docs/49_PERSONAL_INVENTORY_AND_CONSUMABLES.md)
- [50 CARRYING CAPACITY AND ITEM TRANSFERS](docs/50_CARRYING_CAPACITY_AND_ITEM_TRANSFERS.md)
- [51 STORAGE CONTAINERS AND ACCESS](docs/51_STORAGE_CONTAINERS_AND_ACCESS.md)
- [52 HOUSING LEASES AND RECURRING RENT](docs/52_HOUSING_LEASES_AND_RECURRING_RENT.md)
- [53 UTILITY METERING AND MONTHLY BILLS](docs/53_UTILITY_METERING_AND_MONTHLY_BILLS.md)
- [54 HOUSEHOLD APPLIANCES AND UTILITY CONSUMPTION](docs/54_HOUSEHOLD_APPLIANCES_AND_UTILITY_CONSUMPTION.md)
- [55 HOUSEHOLDS AND SHARED FINANCES](docs/55_HOUSEHOLDS_AND_SHARED_FINANCES.md)
- [56 SAVE SLOTS AUTOSAVE AND RECOVERY](docs/56_SAVE_SLOTS_AUTOSAVE_AND_RECOVERY.md)
- [57 NEED DRIVEN NPC AUTONOMY](docs/57_NEED_DRIVEN_NPC_AUTONOMY.md)
- [58 SOCIAL INTERACTIONS AND RELATIONSHIP CHANGES](docs/58_SOCIAL_INTERACTIONS_AND_RELATIONSHIP_CHANGES.md)
- [59 AGE LIFE STAGES AND FAMILY LINKS](docs/59_AGE_LIFE_STAGES_AND_FAMILY_LINKS.md)
- [60 ADULT CONSENT AND INTIMATE INTERACTIONS](docs/60_ADULT_CONSENT_AND_INTIMATE_INTERACTIONS.md)
- [61 TRESPASS DETECTION AND LEGAL INCIDENTS](docs/61_TRESPASS_DETECTION_AND_LEGAL_INCIDENTS.md)
- [62 MOTOR VEHICLES FUEL AND REFUELING](docs/62_MOTOR_VEHICLES_FUEL_AND_REFUELING.md)
- [63 ROAD CLOSURES AND DYNAMIC ROUTE AVAILABILITY](docs/63_ROAD_CLOSURES_AND_DYNAMIC_ROUTE_AVAILABILITY.md)
- [64 VEHICLE WEAR MAINTENANCE AND REPAIRS](docs/64_VEHICLE_WEAR_MAINTENANCE_AND_REPAIRS.md)
- [65 HOURLY TRAFFIC PROFILES AND RUSH HOUR ROUTING](docs/65_HOURLY_TRAFFIC_PROFILES_AND_RUSH_HOUR_ROUTING.md)
- [66 SCHEDULED PUBLIC TRANSPORT AND FARES](docs/66_SCHEDULED_PUBLIC_TRANSPORT_AND_FARES.md)
- [67 MULTI LINE TRANSIT CONNECTIONS AND TRANSFERS](docs/67_MULTI_LINE_TRANSIT_CONNECTIONS_AND_TRANSFERS.md)
- [68 FIRST LAST MILE TRANSIT ACCESS](docs/68_FIRST_LAST_MILE_TRANSIT_ACCESS.md)
- [69 NPC SCHEDULED PUBLIC TRANSPORT COMMUTES](docs/69_NPC_SCHEDULED_PUBLIC_TRANSPORT_COMMUTES.md)
- [70 NPC TRANSIT ARRIVAL DEADLINE PLANNING](docs/70_NPC_TRANSIT_ARRIVAL_DEADLINE_PLANNING.md)
- [71 PUBLIC TRANSPORT SERVICE CLOSURES](docs/71_PUBLIC_TRANSPORT_SERVICE_CLOSURES.md)
- [72 TIME LIMITED PUBLIC TRANSPORT PASSES](docs/72_TIME_LIMITED_PUBLIC_TRANSPORT_PASSES.md)
- [73 ENGINE BENCHMARK EXECUTION PLAN](docs/73_ENGINE_BENCHMARK_EXECUTION_PLAN.md)
- [74 ENGINE SIMULATION BRIDGE CONTRACT](docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md)
- [75 NPC EVIDENCE INDEPENDENCE AND SOURCE RELIABILITY](docs/75_NPC_EVIDENCE_INDEPENDENCE_AND_SOURCE_RELIABILITY.md)
- [76 NPC CLAIM IDENTITY AND INCIDENT LINK SEMANTICS](docs/76_NPC_CLAIM_IDENTITY_AND_INCIDENT_LINK_SEMANTICS.md)

## Politiche del progetto

- Main-only; decisioni interne delegate con DEC-038; nessuna approvazione aggiuntiva per task interni.
- Godot 4.8 è selezione provvisoria, non benchmark finale.
- Windows + Android, single-player offline first, budget 0 €.
- Il gioco Godot è il prodotto; la reference Python è supporto di dominio/test.
- Mai inventare risultati CI, build, benchmark, prove fisiche o compatibilità.
