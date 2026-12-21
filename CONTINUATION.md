# CONTINUATION — LIFE SIMULATION WORLD

> Handoff esteso. Per una ripresa rapida leggere prima [SESSION_START.md](SESSION_START.md), [AGENTS.md](AGENTS.md), [project-state.json](project-state.json) e il [prompt evergreen per nuove chat](NEW_CHAT_PROMPT.md). La repository è la memoria durevole; le conversazioni precedenti sono secondarie. Il flusso autorizzato prevede di lavorare direttamente su main.

> **Nota cronologica:** le sezioni che riportano "pending" o "awaiting verification" descrivono lo stato dei rispettivi checkpoint storici; i successivi closeout esatti-SHA ne registrano il completamento. Per lo stato operativo usare sempre l'ultimo checkpoint e verificare GitHub live.

## Avvio rapido

1. Leggi `SESSION_START.md`: riepiloga stato, vincoli, test, ultime prove e priorità.
2. Leggi `AGENTS.md` per regole permanenti e `project-state.json` per lo stato strutturato.
3. Controlla live su GitHub HEAD, branch, PR aperte, CI e CodeQL. I dati nei file sono baseline, non sostituiscono il controllo live.
4. Apri soltanto i documenti e i file pertinenti all'attività scelta.
5. Segui il backlog corrente e lavora con test, documentazione e verifica sullo SHA esatto.

## Identità del progetto

LIFE SIMULATION WORLD è un simulatore di vita open-world 3D, realistico e single-player inizialmente, con abitanti autonomi, sistemi interconnessi e conseguenze persistenti. La repository contiene il masterplan e un prototipo di simulazione Python indipendente dal motore. **Non contiene ancora il gioco 3D finale né una vertical slice giocabile.**

## Regole che non devono essere ricostruite ogni volta

- Repository canonica e stato operativo: questo repository e `project-state.json`.
- Branch e PR: seguire esattamente `AGENTS.md` e `project-state.json`; attualmente la politica è commit diretti su `main`, senza branch di lavoro o PR.
- Motore: decisione OPEN. Unreal Engine 5.9 è PROPOSED, non selezionato né approvato.
- Piattaforme prioritarie Windows e Android; single-player prima.
- Budget obiettivo €0; nessuna spesa, servizio o dipendenza a pagamento senza approvazione.
- Non usare le specifiche del PC personale per definire requisiti generici del gioco.
- Non inventare benchmark, FPS, risultati su dispositivi fisici o capacità non implementate.
- Tenere distinti OPEN, PROPOSED, APPROVED, IMPLEMENTED e VERIFIED.
- Il prototipo Python è evidenza di logica e simulazione, non il gioco finale né prova di prestazioni su Windows/Android.

## Fonti autorevoli — aprire solo quando servono

1. Decisioni: [docs/06_DECISION_LOG.md](docs/06_DECISION_LOG.md).
2. Requisiti e baseline proprietario: [docs/05_REQUIREMENTS.md](docs/05_REQUIREMENTS.md), [docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md](docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md).
3. Architettura, valutazione motore e contratto host: [docs/07_TECHNICAL_ARCHITECTURE.md](docs/07_TECHNICAL_ARCHITECTURE.md), [docs/34_ENGINE_EVALUATION_AND_TECHNICAL_SPIKES.md](docs/34_ENGINE_EVALUATION_AND_TECHNICAL_SPIKES.md), [docs/73_ENGINE_BENCHMARK_EXECUTION_PLAN.md](docs/73_ENGINE_BENCHMARK_EXECUTION_PLAN.md), [docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md](docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md).
4. Attività e criteri: [docs/28_IMPLEMENTATION_BACKLOG.md](docs/28_IMPLEMENTATION_BACKLOG.md), [docs/29_VALIDATION_MATRIX.md](docs/29_VALIDATION_MATRIX.md).
5. Prototipo: [prototype/reference_sim/README.md](prototype/reference_sim/README.md), codice e test.
6. Evidenza test: [docs/36_REFERENCE_PROTOTYPE_TEST_REPORT.md](docs/36_REFERENCE_PROTOTYPE_TEST_REPORT.md).
7. Benchmark: [benchmarks/README.md](benchmarks/README.md), [benchmarks/REPORT_TEMPLATE.md](benchmarks/REPORT_TEMPLATE.md).

## Comandi standard

Dalla root:

```bash
python scripts/project_snapshot.py --check
python scripts/validate_project_integrity.py
cd prototype/reference_sim
PYTHONPATH=src python -m unittest discover -s tests -v
python run_demo.py
```

PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m unittest discover -s tests -v
```

## Procedura per ogni intervento

- Verificare live la repository prima di agire.
- Scegliere un'attività pronta e ad alto valore; non iniziare task bloccati da decisioni del proprietario o prove mancanti.
- Ispezionare il codice e i test mirati prima di cambiare comportamento.
- Definire criteri di accettazione, aggiungere regressioni e fare la modifica più piccola che risolve il problema.
- Eseguire snapshot check, integrity check e suite completa; usare CI remota se l'ambiente locale non è disponibile.
- Aggiornare solo i documenti che cambiano davvero; non copiare conteggi o SHA storici come se fossero correnti.
- Committare secondo la politica autorizzata, usando expected-SHA per proteggere da aggiornamenti concorrenti.
- Dichiarare VERIFIED solo dopo CI sullo SHA esatto. CodeQL verde significa analisi completata, non assenza di alert o triage.
- Lasciare lo stato strutturato e lo snapshot brevi e sincronizzati.

## Ultimo checkpoint tecnico

Il prototipo SaveStore implementa sostituzione atomica, checksum, backup, autosave, fsync della directory POSIX, lock advisory multiprocesso e recupero dei file temporanei abbandonati con pattern stretti sotto lo stesso lock. I test coprono ENOSPC, terminazione improvvisa prima e dopo `os.replace`, errore di directory-fsync, serializzazione di writer concorrenti e cleanup selettivo.

Limiti ancora aperti: semantica dei lock su filesystem di rete, durabilità specifica Windows/Android, garanzie contro perdita fisica di alimentazione e UI degli slot. Il cleanup non protegge da processi esterni che ignorano il lock. Non dichiarare power-loss safety.

## Ultimo checkpoint integrazione kernel-host

Il kernel espone ora una facciata di riferimento engine-neutral v1 in `lifesim.engine_bridge.SimulationBridge`: lettura del clock autorevole, avanzamento a minuti interi, paginazione del log causale e snapshot JSON scollegati dagli oggetti interni. I 15 test dedicati coprono versione del contratto, validazione, cursori e continuità dopo restore, copie indipendenti e serializzazione delle chiamate concorrenti.

Questo non è ancora l'adattatore del motore: mancano comandi di gameplay validati, read model compatti, port di persistenza e progetto 3D. Il motore resta OPEN; Unreal 5.9 è PROPOSED. Inventario corrente: 413 test (360 kernel, 31 SaveStore, 22 scenari). La baseline registrata prima di questa modifica è CI #245 (380 test) e CodeQL #54 sul commit 03408954ff1b9be79aa9af7a1ab2cec0bd31f78a; per verificare la nuova suite usare i run con head SHA esattamente uguale al nuovo commit.

## Obiettivo della continuità

Massimizzare il progresso utile per sessione senza ripetere la ricognizione: usare lo snapshot per orientarsi, i dati live per autorizzare il lavoro, le fonti dettagliate per il task scelto e la CI sullo SHA esatto per verificarlo.


## Latest checkpoint — SimulationPersistence v1.3

The live `main` head before this increment was `1fa6dafe31bc7babb403bf6d80eb37c35e714146`. Its CI run #252 (419-test suite, 10/10 matrix jobs) and CodeQL run #61 (Python and GitHub Actions) both completed successfully on that exact SHA.

The reference port is implemented in `prototype/reference_sim/src/lifesim/persistence.py`. It delegates all file semantics to SaveStore and exposes save/load/list/delete/autosave via SimulationBridge snapshots. Loading reconstructs a fresh bridge, including command-receipt idempotency from the event log. Eight focused regression tests were added. Exact-SHA verification completed: CI run #254 passed all 10 matrix jobs with 427 tests; CodeQL run #63 completed Python and GitHub Actions analysis on the same commit. The verified inventory is 427 tests (374 kernel, 31 SaveStore, 22 scenarios).

Do not infer production engine integration or platform durability from this Python reference service. Next gate: use the persistence port in a minimal host-facing integration test harness only if it can remain engine-neutral; engine selection and packaged platform benchmarks remain owner-gated.


## Verification closeout — v1.3

Exact HEAD `d13e97308e9cf9a56a845865af43f7b26aa22e3d` is verified by CI run #254 (10/10 jobs, 427 tests) and CodeQL run #63 (Python and GitHub Actions both successful). The only Windows skip remains the intentional case-only filename collision test on a case-insensitive filesystem. CodeQL success records analysis completion, not alert triage.


## Latest NPC planning increment — activity interruption

Added `World.interrupt_activity(person_id, reason)` as a small, schema-neutral step toward interruptible NPC plans. It records a causal interruption event, elapsed/remaining minutes and product context, clears the activity without applying completion-only effects, and permits the existing need planner to reselect an activity. Four regression tests were added. The suite inventory is now 431 tests (378 kernel, 31 SaveStore, 22 scenarios); the last verified baseline remains the 427-test persistence commit until CI and CodeQL complete on this new source SHA.


## Verification closeout — activity interruption

Exact commit `3071ed64dddbf81244357ab118bdb38ab4c6758e` passed CI run #257 (10/10 matrix jobs, 431 tests) and CodeQL run #66 (Python and GitHub Actions both successful). Windows retains one intentional case-insensitive filename skip.

## Latest NPC planning increment — explainable activity selection

Added `World.explain_autonomous_activity(person_id)`, a read-only deterministic decision trace. It exposes occupancy blockers, six ordered candidates, unmet thresholds and missing resource/location/social requirements, plus the exact selected action. `plan_autonomous_activity` delegates to this result so debug output and actual behaviour share one priority implementation. Six regressions cover non-mutation, fallback, home constraints, social target tie-breaking, blockers and product tie-breaking. Current suite inventory: 437 tests (384 kernel, 31 SaveStore, 22 scenarios). The last verified baseline is 431 tests on `3071ed64...`; this new source SHA must pass its own CI and CodeQL before being called verified.


## Verification closeout — explainable NPC planning

Exact commit `0e4ad345b9a76aa3f5585ac33db41b7eb9e1c32e` passed CI run #259 (10/10 matrix jobs, 437 tests) and CodeQL run #68 (Python and GitHub Actions both successful). Windows retains one intentional case-insensitive filename skip.

## Latest host integration increment — activity-plan read model

Added `SimulationBridge.read_activity_plan(person_id)`, a locked, detached JSON-compatible view over `World.explain_autonomous_activity`. The host can inspect candidate priorities, availability reasons and the selected action without triggering side effects or accessing live kernel entities. Three regression tests cover fidelity/non-mutation, unknown or blank identity and nested DTO detachment. Current suite inventory: 440 tests (387 kernel/bridge, 31 SaveStore, 22 scenarios). The 437-test baseline above is verified; the new 440-test source awaits exact-SHA CI and CodeQL.


## Verification closeout — host activity-plan read model v1.4

Exact HEAD `0a0f555efb9cb9387e11bcf23632c4a133c36e8b` passed CI run #261 (10/10 matrix jobs, 440 tests) and CodeQL run #70 (Python and GitHub Actions both successful). Windows retains one intentional case-insensitive filename skip. CodeQL success records analysis completion, not alert triage.

## Latest NPC memory increment — event-backed evidence read model v1.5

Added `SimulationBridge.read_memories(person_id, limit=64)` as a bounded, locked and detached projection of existing participant-linked causal events. The DTO preserves causal metadata and labels provenance narrowly as `participant_event`; it does not equate event participation with perception or comprehension. Confidence remains null and retention follows the event-log lifetime. The legacy string event-ID representation and snapshot schema remain unchanged. Two regression tests cover evidence fidelity, detachment, validation and dangling references. Exact commit `5412d4ab5e9e9d7f0ba88cbacfc92ad217758a5c` passed CI run #267 (10/10 jobs, 442 tests) and CodeQL run #76 (Python and GitHub Actions both successful). Windows retains one intentional case-insensitive filename skip. CodeQL success records analysis completion, not alert triage.


## Latest NPC memory increment — explicit communication provenance v1.6

Added `World.share_memory(sender_id, recipient_id, source_event_id, channel="in_person")` and the sixth idempotent host command `share_memory`. The kernel requires distinct co-located people and a source event already held by the sender. A successful transfer emits `npc.memory_shared` with a detached copy of the source event metadata/payload; the recipient memory projection reports `communication` provenance. Confidence remains unset and communication does not imply belief or comprehension. Two regression tests cover successful transfer/readback/idempotent retry and rejection of remote, unowned and missing evidence. Snapshot schema remains v28. Current inventory: 444 tests (391 kernel, 31 SaveStore, 22 scenarios); exact-SHA CI and CodeQL are pending.


## Verification closeout — explicit NPC memory communication v1.6

Exact commit `bab723325725a791167f8af72d4f33a6284f2b6e` passed CI run #269 (10/10 matrix jobs, 444 tests) and CodeQL run #78 (Python and GitHub Actions both successful). Ubuntu passed all 444 tests; Windows passed 443 with one intentional case-insensitive filename skip. Snapshot and repository-integrity checks passed in the CI matrix. CodeQL success records analysis completion, not alert triage.


## Documentation-head verification — v1.6 baseline

Documentation/state checkpoint `25c8a4df78ef835fb3e8b7f2e801a942198f9ac6` passed CI run #270 (10/10 matrix jobs; 444 tests). The explicit memory-communication code commit `bab723325725a791167f8af72d4f33a6284f2b6e` passed CodeQL run #78 (Python and GitHub Actions). No source-code changes occurred in the documentation checkpoint.


## Final exact-HEAD verification — v1.6

Exact HEAD `d39b5842bf561ed528f477a96a3d8efad4629af8` passed CI run #271 (10/10 matrix jobs, 444 tests) and CodeQL run #80 (Python and GitHub Actions both successful). Snapshot freshness, repository-integrity checks, full test suite and deterministic district smoke test all passed. Ubuntu passed 444; Windows passed 443 with one intentional case-insensitive filesystem skip. CodeQL success records analysis completion, not alert triage.


## Latest NPC memory increment — direct observation provenance v1.7

Added `World.observe_event(observer_id, source_event_id)` and the seventh idempotent bridge command `observe_event`. It only accepts a source event at the current world tick, with one or more participants, and a non-participant observer co-located with every participant. It emits `npc.memory_observed` with detached source metadata/payload and `co_located_same_tick` mode; `read_memories` labels the record `observation`, distinct from `participant_event` and `communication`. Two regression tests cover successful readback/idempotent retry and rejection of remote, stale and participant cases. No schema migration; snapshot remains v28. This is not a complete sensory model and does not infer line of sight, hearing, attention or comprehension. Current inventory: 446 tests (393 kernel, 31 SaveStore, 22 scenarios); exact-SHA CI and CodeQL are pending.


## Memory evidence payload hardening

Centralized JSON-safe detachment for source event payloads in `World.share_memory` and `World.observe_event`. Unsupported objects, NaN/infinity and cyclic payloads are normalized to a stable `ValueError`; `SimulationBridge.dispatch_command` records a normal rejected receipt and emits no partial memory event. One regression exercises both command paths. Snapshot schema remains v28. Current suite inventory: 447 tests (394 kernel, 31 SaveStore, 22 scenarios). Baseline exact-SHA CI #274 and CodeQL #83 passed on `b6944af5482e6cec1be4a9e60cdaccf63fd3fa31` with 446 tests; the new hardening increment awaits verification.


## Bounded NPC memory history pagination — reference v1.9

Extended `SimulationBridge.read_memories(person_id, limit=64, before_sequence=None)` with an exclusive event-log cursor. The default still returns the latest bounded page; passing `next_before_sequence` retrieves the next older page. Each page is chronological and detached; cursor validation rejects booleans, negative values, floats and strings. All memory references are checked for dangling IDs, including those outside the selected page. Two regression tests verify multi-page traversal without gaps/duplicates and invalid/empty cursor handling. No schema migration or mutation. Inventory: 449 tests (396 kernel, 31 SaveStore, 22 scenarios). Baseline exact-SHA CI #275 and CodeQL #84 passed on `a1aeaa672cfc9464d9ef0a20b86826e740d36c15` with 447 tests; the two pagination tests await verification.


## Latest NPC memory increment — bounded multi-recipient propagation v1.12

Added `World.share_memory_many(sender_id, recipient_ids, source_event_id, channel="in_person", retelling=None)` and the tenth idempotent SimulationBridge command, `share_memory_many`. Fan-out is bounded to two through eight distinct recipients. The sender must own the source event; every recipient must be a different person at the sender's current location and must not already hold the source. The complete recipient set is prevalidated before the first delivery event is appended. Each recipient receives a separate `npc.memory_shared` event and event-backed memory reference, preserving a common root, its own event identity and detached sender-authored retelling history. Retries replay the original command receipt without duplicate delivery.

Two new regressions cover the full eight-recipient fan-out limit, per-recipient readback, retelling preservation, idempotent retry, convergence of two separate branches at a common recipient, and rejection of remote/duplicate/self/undersized/oversized recipient sets without partial communication events. The suite inventory is 465 tests (412 kernel/bridge, 31 SaveStore, 22 scenarios). The previous exact-SHA baseline is CI #318 and CodeQL #127 on `ff2ec1b8c22757fe733f8add4ba2c6b709691052`, with 463 tests; the two new fan-out regressions and subsequent documentation/snapshot commits still require exact-final-SHA CI and CodeQL verification.

This increment preserves provenance only. Fan-out branches with the same root are not independent corroboration; no automatic witness counting, semantic drift, confidence, belief or truth adjudication is implemented. No save-schema migration is required. Next priority: define conservative evidence reconciliation and independent-source rules before any confidence or behavioural integration.


## Verification closeout — bounded multi-recipient NPC memory propagation v1.12

The documentation and bridge-command assertion corrections are verified on exact HEAD `dc3c64c8018d18b01b16a4b543a31b77de3f3083`. CI run [#338](https://github.com/progliodario/game-design-masterplan/actions/runs/50644250274) passed all 10 CPython 3.11–3.15 × Ubuntu/Windows jobs: Ubuntu 465/465; Windows 464 passed plus one intentional case-insensitive filesystem skip. Snapshot freshness, repository integrity, the separate 11-test content-manifest suite, full reference suite and deterministic district smoke test passed. CodeQL run [#147](https://github.com/progliodario/game-design-masterplan/actions/runs/50644250275) completed both Python and GitHub Actions analysis on the same exact SHA. CodeQL completion is not an alert-triage statement. The suite inventory remains 465 (412 kernel/bridge, 31 SaveStore, 22 scenarios). The current working branch remains `main`; no open pull requests were found.


## Latest NPC memory increment — causal source-root reconciliation v1.13

The detached SimulationBridge memory read model now resolves causal source roots through shared communication, direct observation, inference and contestation records. Each memory DTO includes ordered/deduplicated source_root_event_ids and distinct_source_root_count. Two different relay events descended from one original event therefore resolve to one root when they converge on a recipient. Inference records recursively union their cited evidence roots. Contestation records expose hypothesis_source_root_event_ids and counter_source_root_event_ids separately while preserving contested/unresolved status. Unknown, malformed and cyclic source references are rejected at read time.

Four regressions cover convergent branches from one root, two genuinely distinct roots, separation of hypothesis/counter roots and cycle/malformed-lineage rejection. The source inventory is 469 tests (416 kernel/bridge, 31 SaveStore, 22 scenarios). Exact SHA `77f9781e4ca61982897b3f8209574f9b3fa0eb79` passed CI [#367](https://github.com/progliodario/game-design-masterplan/actions/runs/50645915308), all 10 CPython 3.11–3.15 × Ubuntu/Windows jobs (Ubuntu 469 passed; Windows 468 passed plus one intentional filesystem-case skip), and CodeQL [#176](https://github.com/progliodario/game-design-masterplan/actions/runs/50645915398), both Python and GitHub Actions. CodeQL completion does not mean zero alerts or completed triage.

This is causal provenance accounting only. Different roots do not prove independent witnesses; the count is not corroboration, confidence or truth. No save-schema migration, automatic adjudication, confidence weighting or behavioural integration is introduced. Next priority is to define conservative evidence-dependence and source-reliability semantics, retaining unresolved outcomes when independence is unknown.



## Latest NPC epistemic design contracts — claim identity and evidence dependence

Documents 75 and 76 are coordinated PROPOSED design contracts only; neither authorizes runtime implementation.

- [Document 76](docs/76_NPC_CLAIM_IDENTITY_AND_INCIDENT_LINK_SEMANTICS.md) separates normalized claim identity, individual assertion identity/polarity, event-log identity, incident identity and explicit evidence links. Claim identity uses typed, versioned fields; object/value belongs to claim identity, while positive/negative/unknown polarity belongs to each assertion and does not change the claim ID. A negative assertion denies the same canonical proposition; a different state value is a different claim and requires an explicit domain-specific incompatibility rule if it is to be compared as mutually exclusive.
- Document 76 prohibits free-text/fuzzy/NLP identity inference, causal-root-to-incident inference, timestamp substitution and generalization of the legal-access incident ID. Missing links remain unknown; malformed/dangling/cyclic links fail closed.
- [Document 75](docs/75_NPC_EVIDENCE_INDEPENDENCE_AND_SOURCE_RELIABILITY.md) defines claim-relative three-valued dependency across causal roots, observers, information paths, incidents and instruments/channels. Distinct event roots do not prove independent evidence; independent observers of one shared incident remain distinct observations.
- Document 19, backlog item 10.22, and validation-matrix section 24 cross-reference these contracts. The backlog explicitly preserves the owner gate for a bounded claim vocabulary and narrow domain.
- No claim DTO, persistence schema, migration, incident clustering, NLP extraction, dependency classifier, confidence/reliability score, truth adjudication or NPC behavioural effect has been introduced. Snapshot schema remains v28.

The polarity boundary was audited and corrected in document 76's Italian summary and canonicalization rules, then reflected in backlog item 10.22. The validation matrix distinguishes same-claim opposite-polarity assertions from different state values. Do not reopen this semantic choice unless the owner approves a different policy.

Verification: the preceding code-bearing commit `d0cda71bce0f9d27b327e75275283dddbc57580f` passed CI #394 (10/10 jobs) and CodeQL #203 (Python and Actions). Later documentation-only commits were superseded while their runs were in progress; therefore the latest documentation HEAD must be checked against its own CI and CodeQL runs before claiming exact-HEAD verification. No local tests were run in this work session.

Next safe step: wait for exact-HEAD CI/CodeQL; then continue a cross-document semantic audit. Implementation remains blocked on owner approval of a bounded claim vocabulary, domain-specific typed values and time/location semantics.



## Follow-up semantic audit — event identity is not incident identity

A cross-document audit of documents 19, 28, 29, 75 and 76 against the current kernel and memory read model confirmed one subtle boundary worth stating explicitly: two direct observations may point to the same source-event ID, but that establishes only that they refer to the same immutable event-log record. It does not create or imply a general incident ID. A common incident relation is known only when an explicit, authorized incident identity/link exists under the future domain contract.

Document 75 §6 now states this distinction in its shared-occurrence example. Document 76 §4 already prohibits inferring incident identity from shared causal roots, participants, location, timestamps or event kinds; validation-matrix section 23 already says the same-source-event observation case must not infer a general incident ID. This is a documentation precision correction only; no runtime behavior or tests changed.

The exact preceding checkpoint `29c4d2ac83be1b4eda52d5458c0f28322a21d7cd` passed CI #399 (10/10) and CodeQL #208 (Python and Actions both successful). The follow-up documentation commit `3c7612f5066909cc6604048628dc20dac60f964a` is the current HEAD; its CI #400 and CodeQL #209 are pending/in progress and must be checked against this exact SHA. No local tests were run. No project-state or generated SESSION_START edit is needed because no implementation status or priority changed.


## Iterative NPC evidence graph hardening

A code-level audit found that recursive source-root resolution could raise `RecursionError` on a valid inference/contestation chain deeper than Python's call-stack limit. The resolver is now iterative depth-first traversal with a request-local memo table. Root order, deduplication, explicit contestation sides and fail-closed cycle/dangling/malformed checks are preserved; no cross-request cache, persisted field, event format or snapshot schema is added.

A regression constructs a 1,100-edge inference chain and requires the original two roots in order. The suite inventory is 470 tests (417 kernel/bridge, 31 SaveStore, 22 scenarios). The implementation and regression are committed; exact-HEAD CI and CodeQL verification are pending. No local tests were run. The next check is the full 10-job CPython 3.11–3.15 × Ubuntu/Windows matrix plus Python/Actions CodeQL on the final SHA.


## Iterative NPC evidence graph hardening — verified

The recursive source-root resolver was replaced by iterative depth-first traversal and a request-local memo table. A 1,100-edge inference-chain regression confirms that valid deep evidence no longer depends on Python recursion depth. Existing root order/deduplication and fail-closed malformed, dangling and cyclic reference behavior remain covered; no persisted cache or save-schema change was introduced. Test inventory: 470 (417 kernel/bridge, 31 SaveStore, 22 scenarios).

Exact current HEAD at this checkpoint: `5ba5442eda418e7ea92d08fd2ca0577e3e134173`. CI #405 passed all 10 CPython 3.11–3.15 × Ubuntu/Windows jobs; Ubuntu 470 passed, Windows 469 passed plus one intentional filesystem-case skip. CodeQL #214 completed successfully for Python and GitHub Actions on the same SHA. No local tests were run. CodeQL workflow success means analysis/upload completed, not that alerts are absent or triaged.

Next safe work: continue independent hardening only where a concrete failure mode and deterministic regression can be identified. The proposed NPC claim/incident semantics remain owner-gated; do not introduce a claim vocabulary, migration, confidence or behaviour policy without approval.


## Final exact-HEAD verification checkpoint

Current HEAD at this checkpoint: `c469b1d5eaa222c1c03f80384372c6a9f3780c2f`. CI #406 passed all 10 CPython 3.11–3.15 × Ubuntu/Windows jobs. Ubuntu ran 470 tests successfully; Windows passed 469 with one intentional filesystem-case skip. CodeQL #215 completed successfully for Python and GitHub Actions on the same exact SHA. The suite inventory is 470 (417 kernel/bridge, 31 SaveStore, 22 scenarios). No local tests were run. CodeQL completion confirms analysis/upload completion, not absence or triage of alerts.


## Windows SaveStore lock retry — verified

Replaced the Windows `msvcrt.LK_LOCK` call with a non-blocking `LK_NBLCK` acquisition helper. The helper retries only `EACCES` contention at 50 ms intervals and immediately propagates unrelated errors. A deterministic test simulates twelve consecutive contention failures before success and checks that `EBADF` is not swallowed. POSIX locking, save envelope, snapshot schema and lock scope are unchanged.

Exact-SHA verification: commit `23470e4603e61f4c6437a0618e97eaf5a5b85d9a`, CI #408 (10/10 matrix jobs successful; 470 Ubuntu tests, 469 Windows passes plus one intentional filesystem-case skip) and CodeQL #217 (Python and Actions both successful). No local tests were run in this session. This does not qualify network filesystems or Android durability.


## SaveStore guarantee reconciliation — verified

Audited the save/recovery specification against the current implementation and regressions. Corrected stale claims that the prototype lacked directory fsync and cross-process locking, removed cross-process coordination from the not-implemented list, and clarified that the shared lock prevents cooperating operations from interleaving but does not make multi-file autosave rotation transactional on process termination or I/O failure. Updated the validation matrix to distinguish lock serialization from post-failure recovery guarantees. Corrected the stale test comment: load/list leave orphan temporary files untouched; the next save reclaims narrowly matched files under the shared lock.

Exact-SHA verification: commit `8210bac8055fe04fc451b67479410feaf90133c7`, CI #410 (10/10 matrix jobs successful; 470 Ubuntu tests, 469 Windows passes plus one intentional filesystem-case skip) and CodeQL #219 (Python and Actions both successful). No runtime behaviour or test inventory changed. No local tests were run.


## Journaled autosave rotation recovery — implementation pending exact-SHA verification

Found that the directory lock serialized autosave rotation but did not make its sequence of primary/backup renames transactional against process termination. Added a pre-mutation staging snapshot and versioned journal. Every public locked SaveStore operation checks for a pending journal and restores the previous complete autosave file set before reading or mutating slots. Staged originals are copied rather than consumed, so recovery can itself be interrupted and retried. One subprocess regression deliberately exits after the first rotation rename, then exits again during rollback, and finally verifies all previous generations are restored.

The current suite inventory is 471 tests (417 kernel/bridge, 32 SaveStore, 22 scenarios). The first CI attempt (#413) stopped at the generated SESSION_START.md freshness check before the suite ran; no test result is claimed yet. CodeQL #222 is pending. No local tests were run.


## Journaled autosave rotation recovery — verified

The multi-file autosave rotation now creates a fsynced staging snapshot and a versioned transaction journal before mutation. Every public locked SaveStore operation checks for a pending journal and restores the previous complete autosave primary/backup set before reading or mutating. Recovery preserves its staged originals, so it is safe to retry after a second abrupt process termination during rollback. The new regression kills a subprocess after the first rotation rename, kills the recovery subprocess after one restored file, then verifies all previous generations and the removal of the journal/staging directory.

Exact-SHA verification: commit `cbd851c96a9d9bd48da701f85a2b830917cffdd6`, CI #415 (10/10 matrix jobs successful; 471 Ubuntu tests, 470 Windows passes plus one intentional filesystem-case skip) and CodeQL #224 (Python and Actions both successful). The first Windows run exposed an fsync error on a read-only staged-copy handle; the handle was changed to writable update mode and the corrected exact-SHA run passed. No local tests were run. Physical power-loss, network-filesystem and target Android storage guarantees remain unqualified.


## Autosave journal validation — fail-closed regressions

Added negative tests for malformed journal JSON, a missing staging directory, and a missing staged recovery file. Each confirms recovery fails with `SaveIntegrityError`, retains the journal and does not overwrite the affected current target. Updated the validation matrix to remove its stale statement that autosave process recovery remained unimplemented. Current suite inventory: 474 tests (417 kernel/bridge, 35 SaveStore, 22 scenarios); exact-SHA verification is pending. No local tests were run.


## Autosave recovery under simulated low storage

Added two deterministic ENOSPC regressions. If staging-copy creation fails before journal publication, no autosave path has been mutated and the next locked operation reclaims the orphan staging directory. If rollback cannot fsync its temporary restored copy, the journal and staged originals remain available and a later attempt can finish recovery without overwriting the current target. These tests complement the malformed-journal, missing-stage and missing-copy fail-closed tests. Current source inventory: 476 tests (417 kernel/bridge, 37 SaveStore, 22 scenarios); the latest completed baseline is CI #418 / CodeQL #227 on `d75e9b08a160bbb78006a056cfcad196245549e1` with 474 tests. No local tests were run.


## Autosave recovery preflight hardening

Found and fixed a partial-recovery validation edge case: a missing later staged file could previously be detected after an earlier autosave target had already been restored. Recovery now preflights every staged file and every target path before mutating any live autosave path. A multi-entry regression verifies both current targets remain byte-for-byte unchanged when the later staged copy is missing. Current source inventory: 477 tests (417 kernel/bridge, 38 SaveStore, 22 scenarios); CI #419 / CodeQL #228 verified the previous 476-test baseline. New exact-SHA verification is pending.


## Autosave destination-type preflight

Added a second multi-entry recovery regression: when all staged copies exist but a later live destination is a directory, recovery must fail during preflight before replacing an earlier target. The test verifies unchanged earlier target bytes and retention of journal/stage. Current source inventory: 478 tests (417 kernel/bridge, 39 SaveStore, 22 scenarios); CI #421 / CodeQL #230 verified the previous 477-test baseline. New exact-SHA verification is pending.


## Autosave journal temporary-file cleanup — implementation pending verification

A focused audit of `_atomic_write` and `_cleanup_orphaned_temps_unlocked` found a filename-pattern gap: publishing `.autosave-rotation.json` creates a temporary path beginning `..autosave-rotation.` (the target stem already starts with a dot), while the general SaveStore pattern accepts only one leading dot. A process killed during journal publication could leave this temp file indefinitely. Added an exact, dedicated pattern for the journal temp and a regression confirming that it is removed under the shared lock, while malformed and similarly named unrelated files are retained. The test inventory is now 479 (417 kernel/bridge, 40 SaveStore, 22 scenarios). Latest completed baseline before this change: CI #424 and CodeQL #233 on `a12d5969ae796914e0c198bd9eeef7928b224bc3` with 478 tests. The new source is awaiting exact-SHA verification; no local tests were run. Physical power-loss, network-filesystem and Android storage qualification remain open.


## Checksummed autosave rotation journal — implementation pending verification

A new audit identified that the rotation journal previously verified the existence and file type of each staged copy but did not detect a staged file whose bytes had changed after the journal was published. New rotations now publish journal version 2 with a SHA-256 digest for every staged original. Recovery validates the complete checksum map and hashes every staged file in the preflight pass before changing any live autosave target; unreadable staged files and digest mismatches fail closed while preserving journal, stage and current live data. Existing version-1 journals remain accepted for compatibility and retain their original validation guarantees (existence/type, but no staged-content digest). A regression changes staged bytes after publication and confirms that recovery raises `SaveIntegrityError` without replacing the live target. The test inventory is 480 (417 kernel/bridge, 41 SaveStore, 22 scenarios). The preceding 479-test baseline is verified by CI #438 and CodeQL #247 on `96c1b18845840eafcd435851de0d5c1e137ffde2` (CI 10/10; both CodeQL analyses succeeded). The 480-test source is awaiting its own exact-SHA CI and CodeQL runs. No local tests were run. Physical power-loss, network-filesystem and Android storage qualification remain open.


A second compatibility regression now exercises successful legacy version-1 journal recovery (not only malformed/missing v1 journals): staged bytes are restored exactly and journal/stage are removed after success. The source inventory is 481 tests (417 kernel/bridge, 42 SaveStore, 22 scenarios). The completed source is verified by CI #571 and CodeQL #380 on exact SHA `8e32e066a2db79fccac7c52b89a537637883d7cb`. Version-2 digests detect accidental staged-file corruption but are not an authentication guarantee against an actor able to rewrite both manifest and stage.


## Latest verified implementation checkpoint — December 21, 2026

The 481-test reference-simulation source at commit `8e32e066a2db79fccac7c52b89a537637883d7cb` passed CI run [#547](https://github.com/progliodario/game-design-masterplan/actions/runs/50710894876): all 10 CPython 3.11–3.15 × Ubuntu/Windows matrix jobs succeeded, Ubuntu ran 481/481 tests, and Windows passed 480 with one intentional case-insensitive-filesystem skip. The separate content-manifest suite passed 13 tests; repository integrity checked 76 numbered documents, sequential section numbering, 139 local Markdown links and content-schema parity. CodeQL run [#356](https://github.com/progliodario/game-design-masterplan/actions/runs/50710894926) completed both Python and GitHub Actions analyses on the same SHA. This records scan completion, not alert absence or triage. No local suite was run in this handoff. Physical power-loss, exhaustive storage-exhaustion, network-filesystem and Android storage qualification remain open. After later documentation or validator commits, always inspect the live `main` HEAD and require new runs on that exact SHA before calling it verified.
