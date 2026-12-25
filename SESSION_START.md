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
- Ultima suite CI registrata: **566 test** sul commit `0c27720ae58099f250400fa07a403a51d2bba09b`.
- Ubuntu: 566 superati; Windows: 565 superati, 1 skip intenzionale per filesystem case-insensitive.
- Python: 3.11–3.15.
- CI: [run #635](https://github.com/progliodario/game-design-masterplan/actions/runs/51497274563) — success; SHA verificato `0c27720ae58099f250400fa07a403a51d2bba09b`.
- CodeQL: [run #465](https://github.com/progliodario/game-design-masterplan/actions/runs/51497274681) — success; SHA `0c27720ae58099f250400fa07a403a51d2bba09b` (analisi completata non significa triage degli alert).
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
- Il batch Godot più recente necessita exact-SHA smoke: workflow #57 sullo SHA 697df2c ha fallito su Linux/Windows per parse error GDScript in main.gd::_build_house(); correzione indentazione inclusa nel batch corrente, non ancora verificata.
- Vertical slice integrata non completata: giornata coerente con player, NPC, negozi, acquisti, inventario, lavoro, relazioni, ambiente, mobilità e salvataggi.
- Android: build CPython/AAR e APK packaging CI distinti dal runtime acceptance; ancora da verificare su device/emulatore clock/person/social/SaveStore/touch/pause/resume/process restart.
- Bande orizzontali frammentate nello screenshot Android non diagnosticate; servono modello/OS/GPU, SHA APK, logcat e confronto renderer prima di attribuire causa.
- GUI playtest Windows, install/upgrade acceptance, profiler Windows/Android e test termici/memoria su hardware nominato ancora aperti.
- Qualità finale: creatore protagonista esteso, animazioni/audio/UI/accessibilità/localizzazione, asset con licenza, streaming regionale e simulation LOD.
- Scope contenuti release 1.0, matrice requisiti completa, migrazioni/recovery finali e release qualification ancora aperti.

## Prossime priorità

1. Verificare il batch corrente con Godot 4.8 exact-SHA: editor import, gameplay smoke Linux/Windows, Windows export e Android APK job; correggere i difetti dai log prima di estendere.
2. Integrare una vera Person kernel-authoritative per il protagonista: stable ID, location, needs, wallet/ledger, lavoro e save/load via SimulationPersistence.
3. Collegare acquisti, prodotti, inventario, consumo e negozi al player kernel; eliminare il corrispondente stato host duplicato con migrazione compatibile.
4. Collegare attività lavorative/task e social gameplay del protagonista a comandi kernel e relazioni persistenti.
5. Chiudere una giornata di gioco integrata e poi la vertical slice coerente secondo docs/13 e PROJECT_COMPASS.
6. Completare acceptance Android su device/emulatore e diagnosticare le bande grafiche solo con evidenza riproducibile.
7. Espandere qualità/content/streaming/LOD, accessibilità e audio; profilare Windows/Android su hardware reale.
8. Definire e qualificare lo scope della release 1.0 senza ridurre la visione alle esclusioni della vertical slice.

## Ripresa rapida

1. Leggi SESSION_START.md, PROJECT_COMPASS.md, AGENTS.md e project-state.json.
2. Verifica una volta live HEAD, branch, PR aperte e workflow/CodeQL recenti; confronta gli SHA completi e i singoli job rilevanti.
3. Segui ROADMAP_TO_COMPLETION.md e docs/28_IMPLEMENTATION_BACKLOG.md; scegli il primo task produzione non completato e non bloccato.
4. Apri soltanto la decisione, requisito, specifica, codice e test pertinenti; non leggere tutti i 76 documenti numerati.
5. DEC-038 delega le decisioni interne: procedi senza approvazione. Se manca un device, lascia aperta solo quella prova e continua il lavoro indipendente.
6. Implementa un batch coerente nel gioco reale; test mirati e build/smoke Godot proporzionati al rischio. Full reference matrix solo per gate ad alto rischio e release.
7. Aggiorna project-state.json e CONTINUATION.md quando cambia lo stato; rigenera SESSION_START.md con scripts/project_snapshot.py --write e verifica --check.
8. Committa direttamente su main con expected SHA; controlla i job CI/CodeQL sullo SHA finale. Non dichiarare prove non eseguite.

## Mappa delle fonti autorevoli

- PROJECT_COMPASS.md — visione finale, confini tra visione/slice/release 1.0, architettura e mappa della repository.
- SESSION_START.md, AGENTS.md e project-state.json — avvio breve, regole permanenti, stato ed evidenze.
- ROADMAP_TO_COMPLETION.md e docs/28_IMPLEMENTATION_BACKLOG.md — ordine vincolante e task immediati.
- docs/06_DECISION_LOG.md, docs/05_REQUIREMENTS.md e docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md — decisioni e preferenze approvate.
- Specifiche di dettaglio docs/13, docs/29, docs/74 e i documenti numerati pertinenti al task; codice e test sono prova dell'implementazione.
- README.md — indice; CONTINUATION.md — handoff breve; NEW_CHAT_PROMPT.md — prompt evergreen; CONTINUATION_HISTORY.md — archivio storico non operativo.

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
