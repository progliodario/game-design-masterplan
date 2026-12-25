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

## Ultima baseline tecnica verificata

- Inventario suite attuale: **576** (511 kernel, 43 SaveStore, 22 scenari).
- Ultima suite CI registrata: **566 test** sul commit `0c27720ae58099f250400fa07a403a51d2bba09b`.
- Ubuntu: 566 superati; Windows: 565 superati, 1 skip intenzionale per filesystem case-insensitive.
- Python: 3.11–3.15.
- CI: [run #635](https://github.com/progliodario/game-design-masterplan/actions/runs/51497274563) — success; SHA verificato `0c27720ae58099f250400fa07a403a51d2bba09b`.
- CodeQL: [run #465](https://github.com/progliodario/game-design-masterplan/actions/runs/51497274681) — success; SHA `0c27720ae58099f250400fa07a403a51d2bba09b` (analisi completata non significa triage degli alert).
- Queste sono le ultime baseline registrate, non una prova sul HEAD live odierno. Per dichiarare verificato il commit corrente, confrontare lo SHA del run con l'HEAD live.

## Sistemi implementati — solo orientamento

- World clock, entity identity, causal event records and versioned snapshots/migrations
- NPC profiles, needs, schedules, activities, commutes and arrival-deadline transit planning
- Directed relationships, social interactions, age/life stages and family links
- Work tasks, skills, businesses, commerce, inventories, storage and carrying capacity
- Households, housing leases, rent, utility metering, bills and appliance consumption
- Road routing, vehicles, fuel, wear, repairs, traffic profiles and temporary closures
- Scheduled public transport, transfers, walking access, service closures, fares and time-limited operator-bound passes
- Local save slots, checksums, atomic replacement, backups, recovery, autosaves and cross-platform slot naming
- POSIX SaveStore directory-entry fsync after atomic replacement; regression coverage for ENOSPC, abrupt process exit before and after replacement, and post-replacement directory-fsync failure
- Cross-process SaveStore advisory locking for save, autosave, load, list and delete operations; two-process generation-serialization regression
- Safe orphan SaveStore temp-file reclamation under the shared cross-process advisory lock, with exact filename matching and unrelated-file/symlink preservation tests
- SimulationBridge v1.1 validated command port for object interaction, travel, social interaction, purchase and product consumption; SHA-256 request fingerprints and persisted event-log receipts prevent duplicate execution across retries/snapshot restore
- SimulationBridge v1.1 compact detached person read model for targeted host/UI refresh
- SimulationBridge v1.2 bounded nearby-entity and interaction-option read model; same-location query, stable typed cursors, detached DTOs and existing access-permission parity
- SimulationBridge v1.3 SimulationPersistence service for detached bridge snapshot save/load, slot listing/deletion and autosave rotation through SaveStore; restored command receipts preserve idempotent retries
- NPC personal-activity interruption with causal reason/timing, no premature completion effects and need-driven replanning through the existing activity planner
- Read-only explain_autonomous_activity decision trace shared by the planner, exposing ordered candidates, deterministic selection and blocker/unavailable reasons without mutating simulation state
- SimulationBridge v1.4 read_activity_plan locked detached read model for the kernel's deterministic explainable NPC activity selection
- Event-backed NPC memory evidence read model with detached causal metadata; no invented observation, confidence or decay
- SimulationBridge v1.6 explicit in-person NPC memory communication command with causal source-event evidence, communication provenance and idempotent retries
- SimulationBridge v1.7 direct same-tick co-located event observation command with causal source evidence, observation provenance and idempotent retries
- Strict shared JSON-detachment validation for NPC memory source evidence, with rejected-command receipts and no partial transfer/observation events
- Bounded backward pagination for event-backed NPC memory history using exclusive event-sequence cursors, preserving the latest-page default and validating dangling references
- Versioned content provenance manifest and dependency-free license metadata validation; initial catalogue intentionally empty
- Evidence-linked NPC inference hypothesis records with source-event ownership, detached provenance and relay-safe hypothesis status; automatic reasoning and confidence calibration remain unimplemented
- Explicit NPC counter-evidence and unresolved contestation records with detached two-sided provenance; neither side is automatically adjudicated
- Bounded NPC social-retelling lineage with stable root event identity, ordered transmission history and an eight-hop cap
- Sender-authored NPC retelling variants with detached original source evidence, ordered reporter/source-event history, bounded relay inheritance and atomic validation
- Bounded multi-recipient NPC memory fan-out with full recipient preflight, separate idempotent delivery events, shared root lineage and convergent branch provenance
- Causal source-root reconciliation in NPC memory read DTOs: recursively resolves communication, observation, inference and contestation evidence; deduplicates convergent branches; keeps hypothesis and counter-evidence roots separate
- Iterative, request-local memoized NPC evidence source-root traversal, with deep-chain regression coverage and unchanged persistence schema
- Windows SaveStore advisory-lock acquisition retries documented EACCES contention with LK_NBLCK at 50 ms intervals; unrelated descriptor errors propagate immediately
- Journaled autosave rotation recovery: preserve and fsync all existing autosave primary/backup files before mutation; recover the previous complete set under the shared lock after process termination; rollback is idempotent when recovery itself is interrupted.
- Narrowly matched orphan cleanup for interrupted autosave journal publication temp files; regression proves exact hidden-name matching and preserves malformed/similarly named unrelated files.
- Version-2 autosave rotation journals record per-staged-file SHA-256 digests; recovery preflights every digest before mutation and remains backward-compatible with version-1 journals. Corrupted staged-copy regression proves fail-closed behaviour.
- Backward-compatible autosave journal format: new v2 journals include per-staged-file SHA-256 digests checked before any live-path mutation; v1 recovery remains supported and is covered by a positive regression.
- Versioned NPC workplace-attendance claim identity (npc.workplace_attendance/v1): strict registered person/building IDs, present_at_workplace predicate, half-open UTC validity interval, canonical SHA-256 claim IDs, separate positive/negative/unknown assertion polarity and stable assertion IDs, optional explicit source-account identity and typed event links; immutable World-validated factories do not mutate event history, NPC memories or schema-v28 snapshots.
- Read-only typed NPC acquisition-provenance projection (DEC-042) over explicit npc.memory_observed, npc.memory_shared, npc.memory_inferred and npc.memory_contested records; separates observer, account author, recipient, channel and source-event IDs, validates stored relay lineage and copied evidence snapshots, preserves unknown/incomplete states, and does not mutate event history, NPC memories or schema-v28 snapshots.
- Bounded claim-relative dependency classifier (DEC-043) verified by full 542-test matrix CI #630 and CodeQL #452 on exact SHA 16bd11c3fb7aec704a5505971ddeb8bb41341cc8; 22 regression tests, dimension-specific unknown/fail-closed behavior, no adjudication or behavioural effects.
- Repeatable, non-destructive SaveStore filesystem qualification harness with caller-selected disposable workspace, privacy-minimized JSON report, fail-closed crash-regression coverage checks and end-to-end CI exercise on Ubuntu/Windows temporary volumes; no physical power-loss claim.
- DEC-045 contextual source-reliability calibration: typed, domain/channel/time-scoped evidence records, separate honesty/competence/recall/access/communication-fidelity dimensions, Wilson 95% intervals, independent-cluster accounting and fail-closed sample gates; 24 focused regressions VERIFIED by CI #635 and CodeQL #465 on exact SHA 0c27720ae58099f250400fa07a403a51d2bba09b.
- DEC-046 permanent production-first development policy: actual engine project and playable vertical slice outrank further Python reference expansion; batch player-facing features, use focused verification, and measure progress by playable outcomes.
- Godot Luca adapter reads schedule and authoritative route_nodes/route_edges from one detached SimulationBridge snapshot per connection; resolves shortest allowed-mode paths, maps route IDs to authored district anchors, follows kernel active_journey progress and shows the next schedule commitment. Host save no longer writes synthetic NPC waypoints; legacy v1 waypoint fields remain load-compatible.

## Ancora incompleto

- Il fix del pannello HUD mobile, aspect expand e controlli direzionali è implementato; la conferma Godot exact-SHA è ancora in corso e la verifica fisica Android resta aperta.
- Riprodurre e diagnosticare le bande orizzontali frammentate nello scenario Android con build/device/logcat e confronto renderer; non attribuire la causa senza evidenza.
- Riprodurre e diagnosticare le bande orizzontali su Android con device/build/logcat e confronto renderer; non attribuire la causa senza evidenza e non bloccare gli interventi indipendenti.
- Completare e verificare l'APK Android integrato sullo SHA esatto, quindi finire acceptance touch, clock, NPC/social, SaveStore, pausa/ripresa e riavvio processo.
- Il binding NPC a schedule e route nodes è implementato ma in attesa di smoke exact-SHA; il demo schedule non definisce una destinazione per l'impegno work, quindi il gioco non inventa un viaggio.
- Completare autosave rotation e feedback di elenco/recupero slot all'avvio.
- Verificare recovery/backoff sidecar con fault injection e playtest GUI Windows quando l'ambiente è disponibile.
- Completare la vertical slice con interni esplorabili, lavoro, economia, bisogni, relazioni, audio e animazioni.
- Profilazione prestazioni/termiche su dispositivi fisici nominati e qualifica target Windows/Android.
- Pipeline asset, localizzazione, accessibilità, streaming regionale e simulation LOD.
- Il modello umanoide e le animazioni idle/walk/run di Luca sono implementati; la verifica esatta di import, smoke e transizione idle→walk su viaggio kernel è pending.
- Il modello umanoide e le animazioni idle/walk/run di Luca, oltre alla proiezione giorno/notte del clock kernel, sono implementati; la verifica Godot exact-SHA è pending.
- I bisogni e il portafoglio del giocatore, le attività domestiche e il turno di lavoro retribuito sono un primo prototipo host-side. Restano da collegare a identità e comandi kernel autorevoli prima della vertical slice integrata; smoke Godot exact-SHA pending.

## Prossime priorità

1. Verificare il batch player needs/casa/lavoro e i precedenti batch HUD, NPC e giorno/notte con Godot 4.8 exact-SHA Linux/Windows smoke; correggere eventuali regressioni.
2. Collegare il giocatore a una vera identità/command path autorevole per lavoro, transazioni e bisogni, evitando di confondere il prototipo host-side con lo stato kernel.
3. Completare un ciclo di acquisto/inventario e una seconda attività lavorativa con prerequisiti e ricompense persistenti.
4. Ampliare le interazioni sociali del giocatore e la persistenza delle relazioni.
5. Completare il restante art pass strada/casa e diagnosticare le bande Android soltanto su device con build/logcat/renderer comparativi.
6. Chiudere APK Android integrato e acceptance touch, clock, NPC/social, SaveStore, pausa/ripresa e riavvio processo su dispositivo/emulatore.
7. Completare autosave rotation, feedback slot e recovery; verificare fault injection sidecar e playtest GUI Windows.
8. Profilare la vertical slice su hardware reale e completare i requisiti residui della release 1.0.

## Ripresa rapida

1. Leggere questo file, `AGENTS.md` e `project-state.json`.
2. Controllare su GitHub repository/branch predefinito/HEAD, branch, PR aperte e ultime CI e CodeQL.
3. Dopo le verifiche live, seguire `ROADMAP_TO_COMPLETION.md` e iniziare dal primo task non completato.
4. Aprire `CONTINUATION.md` solo se manca un dettaglio concreto; leggere decisioni, requisiti, specifiche, backlog, codice e test soltanto per il task scelto.
5. DEC-038 elimina gli owner gate interni; se mancano hardware, accesso o prove fisiche, registrare il limite e proseguire con il task indipendente.
6. Completare un batch di gameplay coerente; verificare con build/smoke e test mirati. Usare la suite reference completa soltanto per gate reference ad alto rischio.
7. Committare direttamente su main con expected SHA e verificare CI e CodeQL sullo SHA esatto.
8. Aggiornare `project-state.json` e `CONTINUATION.md` quando cambia il prossimo task; rigenerare questo file con `python scripts/project_snapshot.py --write`.
9. Lasciare sempre il prossimo task non bloccato, senza ricostruire lo stato dalla cronologia della chat.

## Mappa delle fonti autorevoli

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
