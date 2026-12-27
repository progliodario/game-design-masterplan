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

- Inventario suite attuale: **585** (520 kernel, 43 SaveStore, 22 scenari).
- Ultima suite CI registrata: **585 test** sul commit `df99985db4d8ee2d5373ed409b05fb7885dd0e65`.
- Ubuntu: 585 superati; Windows: 584 superati, 1 skip intenzionale per filesystem case-insensitive.
- Python: 3.11–3.15.
- CI: [run #676](https://github.com/progliodario/game-design-masterplan/actions/runs/52174180726) — success; SHA verificato `df99985db4d8ee2d5373ed409b05fb7885dd0e65`.
- CodeQL: [run #719](https://github.com/progliodario/game-design-masterplan/actions/runs/52174180727) — success; SHA `df99985db4d8ee2d5373ed409b05fb7885dd0e65` (analisi completata non significa triage degli alert).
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

- Integrated vertical slice is not complete: a coherent day combining autonomous NPCs, player routine, work, economy, inventory/storage, relationships, environment, mobility and persistence remains to be demonstrated end-to-end.
- SaveStore envelope v2 atomically checksums kernel world plus player transform/yaw/door and supports legacy host v1 migration. Crash/power-loss fault injection and end-to-end recovery qualification remain open; complete appearance and all object transform persistence also remain open.
- Personal inventory and home pantry are playable and smoke-tested, including bulk transfers and pantry-backed meals, but broad multi-container storage, transfer edge cases and a complete inventory lifecycle remain unfinished.
- Player-originated Luca greeting is kernel-backed and tested for co-location and social-need consequences. Contextual dialogue choices, richer social actions, relationship feedback and long-term social UX remain incomplete.
- Android AAR and APK export, Windows packaged development build, Linux gameplay smoke, Fast and CodeQL passed on exact SHA 0c392a0e78bcbdd23e2452947acbc1ed5952adb7; physical Android device/emulator and Windows GUI acceptance remain open.
- Physical frame-time, CPU/GPU, memory, thermal, battery, install/upgrade and long-session profiling have not been performed; no performance claim is made.
- Previously observed Android horizontal visual corruption remains undiagnosed until reproducible device/GPU/OS/logcat evidence is available.
- Release 1.0 content scope, broad world streaming/LOD, full character creator, complete audio/accessibility/localization and final release qualification remain open.

## Prossime priorità

1. Expand contextual player↔Luca social interaction UI from greeting to a small, meaningful set of kernel-supported actions; show grounded outcomes and relationship changes without duplicating domain logic.
2. Complete personal inventory and storage UX: multi-product/multi-container browsing, quantities, weight/capacity, transfer failures, and persistence through existing kernel read models/commands.
3. Connect domestic activities and contextual objects into a coherent daily loop: rest, hygiene, meals, social interaction, work, Market and clock.
4. Qualify SaveStore envelope v2 with fault-injection/recovery tests for interrupted writes and legacy host v1 migration; extend player appearance/object transform persistence without weakening atomicity.
5. Expand presence/interior transitions and NPC routine continuity beyond starter route nodes.
6. Build and verify a full playable day with player and autonomous NPC routines, work, purchases/consumption, relationships, environment and save/load; then close vertical slice gates.
7. Run physical Android/Windows acceptance and performance profiling only with real named hardware/evidence; finish accessibility, audio, localization, content/LOD and release 1.0 qualification.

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
