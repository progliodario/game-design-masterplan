# SESSION START — LIFE SIMULATION WORLD

> Brief operativo compatto. La repository è la memoria durevole; prima di modificare controllare comunque GitHub live.

## Identità e vincoli non negoziabili

- Repository: [`progliodario/game-design-masterplan`](https://github.com/progliodario/game-design-masterplan); branch: `main`.
- Politica: `main-only`; PR: `direct-commits-to-main`.
- Motore: **OPEN**; Unreal Engine 5.9 è **PROPOSED only; not selected or approved**.
- Piattaforme: Windows, Android; multiplayer: Deferred; single-player first.
- Budget obiettivo: **€0**; dipendenze a pagamento solo con approvazione del proprietario.
- Nessuna decisione creativa, di scope o spesa al posto del proprietario.
- Il prototipo Python non è il gioco 3D finale né prova di prestazioni su piattaforma.

## Suite ed evidenze

- Inventario attuale: **437 test** (384 kernel, 31 SaveStore, 22 scenari).
- Ultima CI verificata: [run #257](https://github.com/progliodario/game-design-masterplan/actions/runs/50623877448), **431 test**, 10/10 job, SHA `3071ed64dddbf81244357ab118bdb38ab4c6758e`.
- Ubuntu 431 pass; Windows 430 pass + 1 skip intenzionale per filesystem case-insensitive.
- CodeQL: [run #66](https://github.com/progliodario/game-design-masterplan/actions/runs/50623877481) — successo su Python e GitHub Actions, SHA `3071ed64dddbf81244357ab118bdb38ab4c6758e`; analisi completata non significa alert triage.
- I sei nuovi test explainable-planner sono ancora da verificare su uno SHA esatto.

## Sistemi implementati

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

## Ancora incompleto

- Final engine selection and production engine project
- Playable 3D world, player controller, camera, animation, audio and game UI
- Production engine adapter, gameplay command API and integrated engine-to-simulation bridge
- Production region streaming and hierarchical simulation LOD
- Windows and Android distributable builds
- Physical-device performance and thermal benchmark evidence
- Integrated playable vertical slice

## Prossime priorità

1. Prepare a minimal executable 3D feasibility slice and comparable Windows/Android benchmark workload only after the open engine-selection gate.
2. Extend NPC planning beyond explainable need-based activity selection: interruptible goal queues, explicit priority/fallback rules, memory and knowledge provenance, and long-run replanning tests.
3. Qualify advisory locking on target local filesystems and assess network-filesystem semantics; qualify Windows/Android storage durability and design player-facing slot UI.
4. Prepare content schema validation, asset/license manifest, repeatable packaging, profiling captures and a clean-checkout build gate.
5. Keep backlog, requirements, decision log, validation matrix and test report synchronized with every implementation change.

## Ripresa rapida

1. Leggere questo file, `AGENTS.md` e `project-state.json`.
2. Controllare HEAD, branch, PR, CI e CodeQL live.
3. Ispezionare solo i file necessari al prossimo task.
4. Aggiungere regressioni, implementare l'incremento più piccolo e verificare snapshot/integrity/suite.
5. Commit diretto su main con expected SHA; verificare CI e CodeQL sul commit esatto.
6. Aggiornare stato, handoff e snapshot senza riportare evidenze obsolete.

## Fonti

- Regole: `AGENTS.md`; stato: `project-state.json`; decisioni: `docs/06_DECISION_LOG.md`.
- Requisiti: `docs/05_REQUIREMENTS.md`, `docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md`.
- Architettura/bridge: `docs/07_TECHNICAL_ARCHITECTURE.md`, `docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md`.
- NPC: `docs/19_NPC_PERSONALITY_SCHEDULES_AND_MEMORY.md`; backlog: `docs/28_IMPLEMENTATION_BACKLOG.md`; validation: `docs/29_VALIDATION_MATRIX.md`.
- Test report: `docs/36_REFERENCE_PROTOTYPE_TEST_REPORT.md`; handoff: `CONTINUATION.md`.

## Comandi locali

```bash
python scripts/project_snapshot.py --check
python scripts/validate_project_integrity.py
cd prototype/reference_sim
PYTHONPATH=src python -m unittest discover -s tests -v
python run_demo.py
```
