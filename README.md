# LIFE SIMULATION WORLD

**Un simulatore di vita 3D open world moderno, realistico e molto ampio.** Il giocatore costruisce liberamente la propria vita; NPC, luoghi, economia, relazioni e ambiente continuano a evolversi autonomamente.

> Working title. Il titolo definitivo non è stato deciso. La visione completa e la mappa di progetto sono in [PROJECT_COMPASS.md](PROJECT_COMPASS.md).

**Obiettivo release 1.0:** una regione offline e single-player realmente esplorabile, con più quartieri collegati (centro urbano, aree residenziali/periferiche e una zona naturale/rurale raggiungibile), percorsi di vita giocabili, NPC persistenti, economia quotidiana, due modalità di mobilità effettive e salvataggi affidabili. La vertical slice in un quartiere è un gate intermedio, non la release.

## Inizia da qui

- [PROJECT_COMPASS.md](PROJECT_COMPASS.md) — visione finale, confini tra visione/slice/release 1.0, architettura, stato e mappa di tutte le fonti.
- [SESSION_START.md](SESSION_START.md) — handoff operativo compatto, generato.
- [AGENTS.md](AGENTS.md) — regole permanenti per agenti e collaboratori.
- [project-state.json](project-state.json) — stato strutturato, prove, priorità e limiti.
- [ROADMAP_TO_COMPLETION.md](ROADMAP_TO_COMPLETION.md) — sequenza vincolante verso la release 1.0.
- [CONTINUATION.md](CONTINUATION.md) — prossimo task e limiti aperti.
- [NEW_CHAT_PROMPT.md](NEW_CHAT_PROMPT.md) — prompt evergreen per nuove chat.

## Current executable status

- **Production project:** Godot 4.8 Standard/GDScript in `production/godot`: distretto/casa, movimento/camera/touch, interazioni, HUD, clock/day-night, protagonista persistente e residenti Luca/Ada/Marta kernel-backed.
- **Player gameplay:** API revision 19, inventory/storage API18, timed activities API19, Market/WorkTask/payroll, planner contestuale e pannello facoltativo «Spunto per oggi». Il kernel resta autorità su bisogni, disponibilità, durata, consumo, tempo, permessi e trasferimenti.
- **Social UX:** dialogo player-selected con Luca, Ada e Marta; riepilogo delle ultime interazioni solo da eventi social.interaction_resolved con provenienza participant_event, canale in_person e presenza sia del player sia del target. Mostra azione/ora/esito, non presume pensieri o comprensione.
- **Storage UX:** zaino e contenitori mostrano kg liberi; livelli di accesso localizzati; i rifiuti kernel per capacità, peso, quantità, permessi e posizione sono tradotti in messaggi italiani con indicazioni di recupero. Il selettore quantità ha un controllo dei limiti nello smoke #213; la regressione host verifica il retry idempotente dopo save/restore nella matrice #733 sullo SHA precedente `099a741...`.
- **Current production-code evidence:** Godot [#213](https://github.com/progliodario/game-design-masterplan/actions/runs/52845425334) e Android CPython AAR [#170](https://github.com/progliodario/game-design-masterplan/actions/runs/52845425215) PASS sullo stesso SHA `b810f87ac8e50b16da908ce3f3741c1ee4d0206c`: Linux headless gameplay/SimulationBridge/save-load smoke, Windows x86_64 development export e Android arm64 debug APK. Fast [#378](https://github.com/progliodario/game-design-masterplan/actions/runs/52845425209) e CodeQL [#812](https://github.com/progliodario/game-design-masterplan/actions/runs/52845425234) PASS anch’essi sullo stesso SHA.
- **Paired full reference/security baseline:** [CI #724](https://github.com/progliodario/game-design-masterplan/actions/runs/52420125406) + [CodeQL #793](https://github.com/progliodario/game-design-masterplan/actions/runs/52420125424), 593 test/10 job PASS sullo stesso SHA `b7fafbc6660c3156a17c25177a3ea82a082479c3`; questa è la baseline canonica congiunta.
- **Newer reference-only matrix:** [#733](https://github.com/progliodario/game-design-masterplan/actions/runs/52845284369), 593 test/10 job PASS sullo SHA `099a741dbd82c8de94545ac4973b7ccf82fc2c64`. CodeQL #811 sul medesimo SHA è stato cancellato, quindi #733 non sostituisce la baseline CI/CodeQL abbinata.
- **Previous cross-platform proof:** Godot [#206](https://github.com/progliodario/game-design-masterplan/actions/runs/52423463851) + AAR [#163](https://github.com/progliodario/game-design-masterplan/actions/runs/52423463773) PASS su Linux/Windows/Android per la guida giornaliera sullo SHA `14bb838e4116eb45da1882374ebba47c8a665326`.
- **Save/persistence:** SaveStore envelope v2 contiene kernel world e player position/yaw/door in un unico record checksummed; migrazione host v1 mantenuta. Fault-injection/power-loss recovery, full appearance/object transforms e crash recovery end-to-end restano aperti.
- **Platform limits:** AAR/APK export non equivalgono a runtime acceptance su telefono. Physical Android device/emulator acceptance, Windows GUI playtest, install/upgrade e profiling frame-time/memoria/termiche non sono stati eseguiti. Le bande orizzontali Android precedentemente segnalate non sono diagnosticate senza riproduzione e logcat.

**593 test cases in the current suite; CI expects 593 Ubuntu passes and 592 Windows passes plus one platform-appropriate skip**

## Ordine di lavoro

La sequenza vincolante è: (1) completare il ciclo storage residuo (categorie/unità, quantità, cross-container, round-trip e idempotenza); (2) giornata coerente e feedback/onboarding, usando la guida e i sistemi kernel-backed; (3) approfondire il dialogo multi-residente e il branching; (4) fault injection/recovery SaveStore v2; (5) vertical slice integrata; (6) espansione regionale; (7) profondità dei percorsi di vita; (8) alpha/content lock, acceptance e release 1.0. Vedere docs/28_IMPLEMENTATION_BACKLOG.md, PROJECT_COMPASS.md e ROADMAP_TO_COMPLETION.md.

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
