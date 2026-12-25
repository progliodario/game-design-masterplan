# SESSION START — LIFE SIMULATION WORLD

> Brief operativo compatto generato da `python scripts/project_snapshot.py --write`. La repository è la memoria durevole; prima di modificare controllare comunque GitHub live.

## Identità e vincoli non negoziabili

- Repository: [`progliodario/game-design-masterplan`](https://github.com/progliodario/game-design-masterplan); branch predefinito: `main`.
- Politica branch: `main-only`; PR: `direct-commits-to-main`.
- Motore: **APPROVED**; Godot 4.8-stable (standard/GDScript) è **APPROVED (PROVISIONAL ENGINE SELECTION) under DEC-038/DEC-047 on 2026-12-24; final comparison and target-device qualification remain open**.
- Piattaforme: Windows, Android; multiplayer: Deferred; single-player first.
- Budget obiettivo: **€0**; dipendenze a pagamento non autorizzate.
- Il proprietario ha delegato con DEC-038 le decisioni interne all'agente: scegliere, motivare, registrare, implementare e verificare senza chiedere ulteriori approvazioni.
- Non spendere denaro, introdurre dipendenze a pagamento o inventare prove fisiche; store publication e azioni legali/account restano esterne.
- Il prototipo Python è evidenza della simulazione indipendente dal motore, non il gioco 3D né un benchmark di piattaforma.
- Modalità permanente DEC-046: production-first; almeno il 70% dello sforzo al gioco reale finché esiste la vertical slice.
- Non ampliare il reference kernel salvo blocchi gameplay concreti; batch di feature giocabili, test mirati e build smoke.
- La scelta motore può essere PROVISIONAL e reversibile; benchmark fisici qualificano ma non bloccano il bootstrap.
- Visione finale, confini vertical slice/release 1.0 e mappa repository: `PROJECT_COMPASS.md`; non rileggere i 76 documenti a ogni chat.

## Ultima baseline tecnica verificata

- Inventario suite attuale: **576** (511 kernel, 43 SaveStore, 22 scenari).
- Ultima suite CI registrata: **576 test** sul commit `06467f6c869883b4018d4b8add541b8ae9a9a1e6`.
- Ubuntu: 576 superati; Windows: 575 superati, 1 skip intenzionale per filesystem case-insensitive.
- Python: 3.11–3.15.
- CI: [run #641](https://github.com/progliodario/game-design-masterplan/actions/runs/51720313874) — success; SHA verificato `06467f6c869883b4018d4b8add541b8ae9a9a1e6`.
- CodeQL: [run #588](https://github.com/progliodario/game-design-masterplan/actions/runs/51720313845) — success; SHA `06467f6c869883b4018d4b8add541b8ae9a9a1e6` (analisi completata non significa triage degli alert).
- Queste sono le ultime baseline registrate, non una prova sul HEAD live odierno. Per dichiarare verificato il commit corrente, confrontare lo SHA del run con l'HEAD live.

## Sistemi implementati — solo orientamento

- World clock, stable entity identity, causal event log, snapshots, schema migrations and engine-neutral SimulationBridge.
- NPC profiles, needs, schedules, activities, work attendance, commutes, journeys and route planning.
- Directed relationships, social actions, age/life stages, family links and adult consent state machine.
- Work tasks, skills, occupations, wages, business accounts, products, prices, sales, services and restocking.
- Personal inventory, consumables, carrying capacity, item transfers, storage containers and access permissions.
- Households, shared finances, housing leases, rent, utility metering, bills and appliance consumption.
- Weather states/transitions, road closures, traffic profiles, vehicles, fuel, wear, repairs and scheduled public transport.
- Legal/trespass incidents and abstract fines; contextual property/object access rules.
- SaveStore manual slots, backups, atomic writes, autosave journals, recovery and cross-process locking.
- SimulationPersistence host port for save/load/list/delete/autosave; idempotent Bridge commands and detached read models.
- NPC memory provenance, communication, observation, inference, contestation, lineage, root reconciliation and contextual source reliability.
- Content provenance/license manifest validator; catalogue intentionally empty pending real assets.

## Ancora incompleto

- Player Godot non ancora rappresentato da una Person kernel-authoritative: serve identità stabile e read/command path per posizione, needs, wallet/ledger, lavoro, inventario, relazioni e persistenza.
- Needs, wallet iniziale e shift da 30 minuti/40 euro sono prototipi host-side; rimuovere duplicazioni dopo l'integrazione kernel e migrare save locali v1.
- Godot workflow #77 sullo SHA 6dfbd5b382d59624b9166a2284a30583eff10b21: editor import completato su Linux e Windows; i due gameplay smoke sono stati cancellati dal meccanismo concurrency quando un push successivo ha sostituito il run. L'export APK Android è fallito perché Gradle non ha risolto il marker plugin org.jetbrains.kotlin.android:2.1.21. CPython Android runtime/AAR workflow #32 è riuscito sullo stesso SHA. Il successivo Fast #159 è passato sullo SHA 14bf5341d7181c257b017eae0f13c81cb9d2170e; CodeQL #592 è in corso. Non dichiarare gameplay smoke, APK export o device acceptance pass.
- Vertical slice integrata non completata: giornata coerente con player, NPC, negozi, acquisti, inventario, lavoro, relazioni, ambiente, mobilità e salvataggi.
- Android: CPython runtime/plugin AAR build #32 è riuscita sullo SHA 6dfbd5. Godot APK export #77 è fallito durante la risoluzione Gradle del plugin org.jetbrains.kotlin.android:2.1.21, pur avendo scaricato l'AAR; il log non prova un difetto del codice Kotlin/JNI. Occorre isolare la causa di risoluzione Gradle e ottenere un APK sullo stesso SHA; runtime init/handshake e acceptance fisica restano OPEN.
- Bande orizzontali frammentate nello screenshot Android non diagnosticate; servono modello/OS/GPU, SHA APK, logcat e confronto renderer prima di attribuire causa.
- GUI playtest Windows, install/upgrade acceptance, profiler Windows/Android e test termici/memoria su hardware nominato ancora aperti.
- Qualità finale: creatore protagonista esteso, animazioni/audio/UI/accessibilità/localizzazione, asset con licenza, streaming regionale e simulation LOD.
- Scope contenuti release 1.0, matrice requisiti completa, migrazioni/recovery finali e release qualification ancora aperti.

## Prossime priorità

1. Risolvere la riproducibilità dell'export Android: confrontare il Gradle project generato da Godot con il build Android plugin che passa; identificare perché il marker org.jetbrains.kotlin.android:2.1.21 non viene risolto, correggere template/repository/versione in modo supportato e ripetere APK export.
2. Ottenere gameplay smoke Godot headless su Linux e Windows e Windows export sullo stesso SHA, senza cancellazioni da concurrency; poi verificare APK Android packaging sullo stesso commit.
3. Integrare una vera Person kernel-authoritative per il protagonista: stable ID, location, needs, wallet/ledger, lavoro e save/load via SimulationPersistence.
4. Collegare acquisti, prodotti, inventario, consumo e negozi al player kernel; eliminare il corrispondente stato host duplicato con migrazione compatibile.
5. Collegare attività lavorative/task e social gameplay del protagonista a comandi kernel e relazioni persistenti.
6. Chiudere una giornata di gioco integrata e poi la vertical slice coerente secondo docs/13 e PROJECT_COMPASS.
7. Completare acceptance Android su device/emulatore e diagnosticare le bande grafiche solo con evidenza riproducibile.
8. Espandere qualità/content/streaming/LOD, accessibilità e audio; profilare Windows/Android su hardware reale.
9. Definire e qualificare lo scope della release 1.0 senza ridurre la visione alle esclusioni della vertical slice.

## Ripresa rapida

1. Leggere questo file, `PROJECT_COMPASS.md`, `AGENTS.md` e `project-state.json`.
2. Controllare su GitHub repository/branch predefinito/HEAD, branch, PR aperte e ultime CI e CodeQL.
3. Dopo le verifiche live, seguire `ROADMAP_TO_COMPLETION.md` e iniziare dal primo task non completato.
4. Aprire `CONTINUATION.md` solo se manca un dettaglio concreto; leggere decisioni, requisiti, specifiche, backlog, codice e test soltanto per il task scelto.
5. DEC-038 elimina gli owner gate interni; se mancano hardware, accesso o prove fisiche, registrare il limite e proseguire con il task indipendente.
6. Completare un batch di gameplay coerente; verificare con build/smoke e test mirati. Usare la suite reference completa soltanto per gate reference ad alto rischio.
7. Committare direttamente su main con expected SHA e verificare CI e CodeQL sullo SHA esatto.
8. Aggiornare `project-state.json` e `CONTINUATION.md` quando cambia il prossimo task; rigenerare questo file con `python scripts/project_snapshot.py --write`.
9. Lasciare sempre il prossimo task non bloccato, senza ricostruire lo stato dalla cronologia della chat.

## Mappa delle fonti autorevoli

- Visione, scope e mappa rapida del progetto: `PROJECT_COMPASS.md`.
- Regole permanenti: `AGENTS.md`.
- Stato strutturato, vincoli, prove e priorità: `project-state.json`.
- Decisioni e stato proposta/approvazione: `docs/06_DECISION_LOG.md`.
- Requisiti e baseline proprietario: `docs/05_REQUIREMENTS.md`, `docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md`.
- Architettura e prove motore: `docs/07_TECHNICAL_ARCHITECTURE.md`, `docs/34_ENGINE_EVALUATION_AND_TECHNICAL_SPIKES.md`, `docs/73_ENGINE_BENCHMARK_EXECUTION_PLAN.md`, `docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md`.
- Task e validazione: `docs/28_IMPLEMENTATION_BACKLOG.md`, `docs/29_VALIDATION_MATRIX.md`.
- Codice/test prototipo: `prototype/reference_sim/`; report: `docs/36_REFERENCE_PROTOTYPE_TEST_REPORT.md`.
- Ordine vincolante delle fasi e gate fino alla release 1.0: `ROADMAP_TO_COMPLETION.md`.
- Handoff breve: `CONTINUATION.md`; archivio storico non operativo: `CONTINUATION_HISTORY.md`; prompt evergreen: `NEW_CHAT_PROMPT.md`.

## Verifica in base al rischio

Modifiche documentali/configurazione:

```bash
python scripts/project_snapshot.py --check
python scripts/validate_project_integrity.py
```

Modifiche localizzate al reference: usare `python scripts/run_targeted_tests.py --base BASE_SHA --head HEAD_SHA`.
Modifiche engine/gameplay: compilare il target interessato ed eseguire smoke/acceptance gameplay.
Suite reference completa soltanto per cambi reference ad alto rischio, gate significativi o release:

```bash
cd prototype/reference_sim
PYTHONPATH=src python -m unittest discover -s tests -v
python run_demo.py
```
