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

- Player kernel authority is broad but not complete: stable identity, presence, needs/energy, Market purchases/consumption and API revision 14 employment/WorkTask/payroll are integrated. Godot #122 verified public active-WorkTask save/load round-trip on Linux; Windows/Android export also passed on exact SHA e52b4d2. Current HEAD d66855c adds staged host-save finalization after kernel save and awaited F5/F9; Fast #235/CodeQL #668 pass, Godot #124 Linux/Windows pass and Android APK waits for AAR #79. Full transform/appearance unification, wider inventory/storage and complete relationships remain open.
- Market and work gameplay passed Godot #122 Linux/Windows smoke on SHA e52b4d2, including groceries purchase/consumption, WorkTask payroll and active-task save/load through public Godot save/load. Windows export, Android arm64 APK and same-SHA CPython AAR #77 passed. Physical Android device acceptance remains open.
- The source inventory is 584 (519 kernel/bridge/domain, 43 SaveStore, 22 scenarios). Full matrix #655, Fast #226 and CodeQL #659 passed on SHA a92db9c70f742677e7f65f4366d34cc32effb8c3. Fast #235 and CodeQL #668 passed on current HEAD d66855c; no newer full reference matrix has run because reference source was not changed.
- Vertical slice integrata non completata: giornata coerente con player, NPC, negozi, acquisti, inventario, lavoro, relazioni, ambiente, mobilità e salvataggi.
- Android: same-SHA CPython AAR #77 and integrated APK export #122 passed on SHA e52b4d2. Current HEAD d66855c AAR #79 and Godot #124 APK export are still in progress; physical device/emulator acceptance (startup, commands, SaveStore, lifecycle, visual rendering and performance) remains open.
- Bande orizzontali frammentate nello screenshot Android non diagnosticate; servono modello/OS/GPU, SHA APK, logcat e confronto renderer prima di attribuire causa.
- GUI playtest Windows, install/upgrade acceptance, profiler Windows/Android e test termici/memoria su hardware nominato ancora aperti.
- Qualità finale: creatore protagonista esteso, animazioni/audio/UI/accessibilità/localizzazione, asset con licenza, streaming regionale e simulation LOD.
- Scope contenuti release 1.0, matrice requisiti completa, migrazioni/recovery finali e release qualification ancora aperti.

## Prossime priorità

1. Chiudere e registrare Godot #124 e CPython AAR #79 sullo SHA d66855c; se il workflow è completato, allineare il record exact-SHA e ripetere soltanto ciò che è fallito.
2. Rendere la persistenza host/kernel robusta anche in caso di crash tra commit SaveStore e rename host; definire un recovery marker o una singola authority record e testare backup/recovery.
3. Unificare posizione, orientamento, porta, identità, bisogni, wallet, inventario e WorkTask attraverso SimulationPersistence; mantenere migrazione v1 esplicita e nessuna doppia authority.
4. Estendere acceptance del Market/Work HUD a fondi insufficienti, stock esaurito, capacità, errori di bridge, retry idempotente, annullamento e restore.
5. Ampliare inventario/storage multi-prodotto e relazioni persistenti del protagonista, con UI e comandi kernel reali.
6. Ampliare presence oltre route-node starter con aree, interni, siti e passaggi espliciti, mantenendo ownership e travel invariants.
7. Completare una giornata integrata (routine NPC, lavoro, acquisti/consumo, relazione, clock/ambiente e salvataggio) e chiudere vertical slice secondo PROJECT_COMPASS.
8. Completare Android device/emulator acceptance e Windows GUI playtest su hardware nominato; profiling e diagnostica grafica solo con evidenza riproducibile.
9. Espandere qualità/content/streaming/LOD, accessibilità, audio e release qualification 1.0.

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
