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

- Inventario suite attuale: **593** (528 kernel, 43 SaveStore, 22 scenari).
- Ultima suite CI registrata: **593 test** sul commit `099a741dbd82c8de94545ac4973b7ccf82fc2c64`.
- Ubuntu: 593 superati; Windows: 592 superati, 1 skip intenzionale per filesystem case-insensitive.
- Python: 3.11–3.15.
- CI: [run #724](https://github.com/progliodario/game-design-masterplan/actions/runs/52420125406) — success; SHA verificato `b7fafbc6660c3156a17c25177a3ea82a082479c3`.
- CodeQL: [run #793](https://github.com/progliodario/game-design-masterplan/actions/runs/52420125424) — success; SHA `b7fafbc6660c3156a17c25177a3ea82a082479c3` (analisi completata non significa triage degli alert).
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
- Distinct protagonist Person bootstrap (player-protagonist) with legacy-slot backfill, persistent SaveStore identity and coarse presence registration through validated route-node IDs; player-originated Luca greeting is kernel-backed and covered by Godot #163 co-location/social-need smoke on gameplay SHA 0c392a0e78bcbdd23e2452947acbc1ed5952adb7.
- Kernel-authoritative player needs, wallet/ledger, Market purchases/consumption, WorkTask/payroll, personal inventory, home pantry single/bulk transfers and pantry-backed meals are integrated into Godot. Current storage HUD adds remaining kg, Italian access labels and recovery-oriented translations for canonical kernel rejections; these remain presentation-only.
- Player-selected Luca social dialogue panel (Godot) backed by SimulationBridge API revision 17 read_social_context: kernel computes action availability from co-location and reciprocal trust, returns detached directional relationship dimensions, validates each selected idempotent command and supplies actual before/after values for UI feedback; new kernel/bridge/host tests and Godot acceptance smoke are added, pending exact-SHA validation.
- API revision 18 Godot multi-container inventory: bag, home pantry, private cupboard and Market locker; current-building container discovery, single/bulk transfer controls and kernel-enforced local access. Published on b780873faef88d20de93c3144f5ce99c71764d42; exact-SHA smoke and matrix pending.
- API18 Godot multi-container inventory: bag, home pantry, private cupboard and Market locker; current-building container discovery, single/bulk transfers, capacity/weight display and kernel-backed pantry meals. Location guards are covered by three new tests; 591-test matrix #697 and Godot #171 Linux headless smoke passed.
- API19 timed player activities (verified): kernel-owned start_activity command, duration/completion, need relief/product consumption, home identity/occupancy, hourly sleep/rest recovery, serialized world-clock fast-forward, timed shower/sleep/relax/consume/work UI. Full matrix #709 (593 tests) and Godot #180 Linux headless/Windows smoke passed.
- Godot contextual player activity planner: read-only kernel `read_activity_plan`, HUD suggestion only for an available candidate, fresh plan re-read before activation, `start_activity` dispatch with normalized need-relief integers and omitted nullable product/target IDs. Godot #192 Linux headless smoke verifies contextual shower suggestion, button activation, 10-minute clock advance and one-time hygiene relief; Windows package also passed.
- Player activity planner HUD with kernel-derived resource/location blocker explanations; separate compact hint panel preserves the 200 px status panel. A facultative 'Spunto per oggi' panel combines read-only kernel clock, activity plan, needs, location and active work context; Godot #206 fully verified Linux/Windows/Android packaging on 14bb838, and Godot #210 re-exercises the panel on current SHA.
- Godot multi-resident social roster (Luca, Ada, Marta) bound to existing kernel Person IDs: per-resident schedule/route/read models, distinct outfit colors, target-ID-parametric social context and idempotent selected-action dispatch to the active NPC. The social panel adds an event-backed history limited to in-person participant_event records with both player and target resident; it reports action/time/outcome without mental-state inference. Godot #210 Linux smoke passes on current SHA; Windows export passes, Android packaging pending.

## Ancora incompleto

- Integrated vertical slice is not complete: connect the kernel-backed contextual activity planner to a coherent playable day combining morning/evening routine, needs, meals/storage, travel, social choices, work/payroll, economy and robust save/load. Add player-facing goals and feedback for unmet needs/resources without creating a punitive grind.
- Initial multi-resident dialogue and a bounded event-participation history are implemented and smoke-tested for Luca, Ada and Marta. Remaining: data-driven discovery of arbitrary residents, branching authored dialogue, knowledge/inference-aware responses and deeper relationship/social consequences.
- API18 multi-container inventory and location guards are integrated. The shared quantity selector has a Godot #213 bounds regression; host tests cover retry idempotency after save/restore in full matrix #733 on prior SHA 099a741. Remaining: broader product categories/units, production-game cross-container/save-load round-trip acceptance, lifecycle qualification and no-duplication proof on current production SHA.
- SaveStore envelope v2 checksums kernel world plus player transform/yaw/door and supports legacy host v1 migration. Crash/power-loss fault injection, multi-slot/autosave recovery qualification and full appearance/object-transform persistence remain open.
- NPC presence/interior transitions and routine continuity beyond starter route nodes remain incomplete.
- Regional world scope, streaming/LOD, multiple connected neighborhoods, playable transport breadth and the complete 1.0 content contract remain open.
- Physical Android device/emulator acceptance, Windows GUI playtest, install/upgrade acceptance and real frame-time/memory/thermal/battery profiling have not been performed.
- Previously observed Android horizontal visual corruption remains undiagnosed until reproducible device/GPU/OS/logcat evidence is available.
- Accessibility, localization, full audio/animation coverage, final asset licensing/content pass and release 1.0 qualification remain open.

## Prossime priorità

1. P1 — Complete storage/inventory lifecycle: broaden product categories and units, verify quantity selection and cross-container movement in production, qualify save/load round-trip without duplication and retry idempotency. Godot #213 covers selector bounds; reference matrix #733 covers retry-after-restore on SHA 099a741. Keep kernel authority for every check and effect.
2. P1 — Integrate the existing daily guidance, needs, meals/storage, travel, social dialogue, Market/work shifts/payroll, clock and save/load into a coherent playable day with clear optional goals and non-punitive feedback.
3. P1 — Deepen resident dialogue with data-driven roster discovery, authored branching and contextual responses; use event-backed history carefully and keep inference/knowledge semantics in the kernel.
4. P2 — Qualify SaveStore envelope v2 with fault injection, last-known-good recovery, multi-slot/autosave, force-stop/restart, legacy migration and retry idempotency; persist remaining appearance/object transforms.
5. P3 — Close the integrated vertical slice: autonomous NPCs, meaningful choices, work/economy, environment, at least two playable mobility modes, UI/audio/animation and save/load.
6. P4 — Expand the slice into a connected region with urban, residential/peripheral and natural/rural areas, streaming/LOD and persistent NPC state.
7. P5 — Deepen selected careers, education, relationships/family/care, housing/economy, business, transport and systemic consequences; broaden remaining roles data-first.
8. P6 — Map Q01–Q40 to 1.0 INCLUDED/DEFERRED/REJECTED, then complete Windows/Android device acceptance, profiling, accessibility, localization, audio, licensing and release qualification.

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
