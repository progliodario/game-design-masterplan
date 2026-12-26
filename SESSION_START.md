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

- Inventario suite attuale: **584** (519 kernel, 43 SaveStore, 22 scenari).
- Ultima suite CI registrata: **584 test** sul commit `a92db9c70f742677e7f65f4366d34cc32effb8c3`.
- Ubuntu: 584 superati; Windows: 583 superati, 1 skip intenzionale per filesystem case-insensitive.
- Python: 3.11–3.15.
- CI: [run #655](https://github.com/progliodario/game-design-masterplan/actions/runs/51892861813) — success; SHA verificato `a92db9c70f742677e7f65f4366d34cc32effb8c3`.
- CodeQL: [run #659](https://github.com/progliodario/game-design-masterplan/actions/runs/51892861842) — success; SHA `a92db9c70f742677e7f65f4366d34cc32effb8c3` (analisi completata non significa triage degli alert).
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
- Distinct protagonist Person bootstrap (player-protagonist) with legacy-slot backfill, persistent SaveStore identity and coarse presence registration through validated route-node IDs; player-originated Luca social command (source implementation landed, current exact-SHA smoke pending).
- Kernel-authoritative player need updates (`adjust_needs`) with atomic validation, clamping, energy projection, command replay protection and a Godot HUD read from `read_person`; connected sleep/shower/relax actions use it. Paid meals and work shifts are intentionally gated pending ledger and Job/WorkTask integration.

## Ancora incompleto

- Player kernel authority is partial only in breadth: stable identity, presence, needs/energy, Market purchases/consumption and API revision 14 employment/WorkTask/payroll commands plus Godot UI are implemented. Linux smoke is verified; Windows/Android exact-SHA acceptance, save/load during an active task, broader inventory/storage, complete relationships and transform/appearance persistence remain open.
- Market and work gameplay passed Godot Linux smoke #117 on SHA 6a4bde1, including groceries purchase/consumption and WorkTask payroll. Windows export/packaged sidecar and Android APK jobs remain in progress; Android device acceptance is separate.
- The source inventory is 584 (519 kernel/bridge/domain, 43 SaveStore, 22 scenarios). Fast #224 and CodeQL #657 passed on 6a4bde1. The latest full matrix remains #642 at 576 tests; matrix #654 on the updated 584-test source is queued and must finish all 10 CPython 3.11–3.15 × Ubuntu/Windows jobs before a new full-suite claim.
- Vertical slice integrata non completata: giornata coerente con player, NPC, negozi, acquisti, inventario, lavoro, relazioni, ambiente, mobilità e salvataggi.
- Android: CPython embedded runtime/AAR build #72 and integrated APK export are in progress on the API14/WorkTask source SHA. APK export is not runtime/device acceptance; emulator/device handshake, save/load, pause/resume and lifecycle remain open.
- Bande orizzontali frammentate nello screenshot Android non diagnosticate; servono modello/OS/GPU, SHA APK, logcat e confronto renderer prima di attribuire causa.
- GUI playtest Windows, install/upgrade acceptance, profiler Windows/Android e test termici/memoria su hardware nominato ancora aperti.
- Qualità finale: creatore protagonista esteso, animazioni/audio/UI/accessibilità/localizzazione, asset con licenza, streaming regionale e simulation LOD.
- Scope contenuti release 1.0, matrice requisiti completa, migrazioni/recovery finali e release qualification ancora aperti.

## Prossime priorità

1. Chiudere Godot #117 su Windows export/packaged sidecar e Android APK sullo stesso SHA; non confondere APK export con device acceptance.
2. Chiudere full reference matrix #654 su inventario 584 e mantenere Fast #224/CodeQL #657 come prove mirate e security distinte.
3. Rendere robusto il ciclo lavoro con save/load durante task, fallimenti/annullamento, feedback di retry e verifica del saldo dopo restore.
4. Completare acceptance Market per fondi insufficienti, stock esaurito, capacità/peso, retry e save/load su tutti i target.
5. Unificare save/load della trasformazione/appearance Godot con gli slot SimulationPersistence.
6. Ampliare inventario/storage multi-prodotto e relazioni player, poi completare una giornata integrata.
7. Ampliare presence oltre i quattro route-node starter con aree, interni, siti e passaggi espliciti.
8. Chiudere la vertical slice coerente secondo PROJECT_COMPASS senza ridurre la visione open-world o lo scope intenzionale della release 1.0.
9. Completare Android device/emulator acceptance e Windows GUI playtest su hardware nominato; profiling e diagnostica grafica solo con evidenza riproducibile.
10. Espandere qualità/content/streaming/LOD, accessibilità, audio e release qualification 1.0.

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
