# CONTINUATION — LIFE SIMULATION WORLD

> **Scopo:** pagina di consegna autonoma per una nuova chat o un nuovo assistente. La repository deve bastare per riprendere il progetto senza consultare conversazioni precedenti.

## Avvio rapido obbligatorio

0. Per una chat nuova, incollare [NEW_CHAT_PROMPT.md](NEW_CHAT_PROMPT.md) come messaggio iniziale: è riutilizzabile e non contiene riferimenti temporali o SHA congelati.
1. Leggere questo file e [AGENTS.md](AGENTS.md).
2. Leggere [project-state.json](project-state.json): contiene stato strutturato, vincoli operativi, evidenze di test e priorità.
3. Controllare su GitHub lo stato **attuale** di main, i branch, le PR aperte e le ultime esecuzioni Actions. I riferimenti di commit e CI qui riportati sono una fotografia verificata, non sostituiscono il controllo live.
4. Consultare [README.md](README.md), poi i documenti specifici elencati nella sezione Fonti di verità.
5. Continuare direttamente su main, con test e documentazione aggiornati. Non chiedere all'utente di ripetere decisioni già registrate qui.

## Identità e obiettivo

**LIFE SIMULATION WORLD** è un progetto di simulatore di vita open-world 3D, moderno, realistico, inizialmente single-player, con abitanti autonomi, sistemi interconnessi e conseguenze persistenti. Piattaforme prioritarie: Windows e Android. Il nome è provvisorio.

La repository contiene un masterplan di design esteso e un prototipo di simulazione di riferimento in Python, indipendente dal motore. **Non contiene ancora il gioco 3D finale né una vertical slice giocabile.** Non descrivere il prototipo Python come gioco completo.

## Vincoli operativi non negoziabili

- **Branch:** mantenere soltanto main; commit direttamente su main.
- **Niente branch di lavoro o pull request**, salvo richiesta esplicita successiva del proprietario.
- Non eliminare tag o cronologia commit per pulire la repository.
- Non convertire mai una proposta in decisione approvata senza esplicita approvazione.
- Unreal Engine 5.9 è un candidato PROPOSTO, **non un motore selezionato**. La scelta resta aperta fino a prove comparative e decisione esplicita.
- Non usare le specifiche del PC personale del proprietario come vincolo per i requisiti del gioco. Definire profili Windows minimi e consigliati generici e indipendenti.
- Target di spesa: €0. Nessun acquisto, servizio, asset, plugin o dipendenza a pagamento senza approvazione esplicita.
- Single-player prima; multiplayer rinviato.
- Tenere allineate le documentazioni italiana e inglese.
- Non inventare benchmark, FPS, risultati su dispositivi fisici o capacità non implementate.
- Ogni cambiamento significativo deve avere requisiti, criteri di accettazione, test e documentazione.

## Stato tecnico verificato da cui ripartire

All'ultima verifica documentata:
- branch remoto unico: main;
- nessuna PR aperta;
- test di riferimento verificati: **380** (327 kernel, 31 save-store, 22 scenari);
- Ubuntu: 380 superati; Windows: 379 superati e 1 skip intenzionale per filesystem case-insensitive;
- Windows: 377 superati e 1 skip intenzionale per il test che richiede due nomi file distinti con sola differenza di maiuscole/minuscole;
- Compatibilità verificata: CPython 3.11, 3.12, 3.13, 3.14 e 3.15 su Ubuntu e Windows (10 job completati con successo). Python 3.10 è stato rimosso perché ha raggiunto EOL il 2026-10-01.
- Ogni job esegue compilazione, integrity check, suite completa da 373 test e smoke test dello scenario deterministico; Windows ha uno skip intenzionale per il test che richiede due file con sola differenza di maiuscole/minuscole.
- Ultima evidenza CI: [GitHub Actions #227](https://github.com/progliodario/game-design-masterplan/actions/runs/50574286574), SUCCESS, commit `638eb71b2bfb4d709f148b2d9bc4894136948474`.
- Ultima analisi CodeQL: [GitHub Actions #36](https://github.com/progliodario/game-design-masterplan/actions/runs/50574286546), SUCCESS su Python e GitHub Actions. Un esito success indica che l’analisi è terminata e i risultati sono stati caricati; non equivale a dichiarare che non esistano alert o che siano stati tutti triagiati.
- Per qualsiasi commit successivo, verificare sempre il run sullo SHA esatto corrente prima di dichiararlo VERIFIED.

Questi numeri sono un **baseline storico verificato**, non una garanzia sullo stato corrente: controllare sempre la CI dopo ogni nuova modifica e usare il risultato più recente completato.

## Cosa esiste nel prototipo

Il kernel di riferimento copre, con diversi livelli di profondità e test: identità e tempo del mondo; eventi causali; NPC, bisogni, attività, orari e spostamenti; relazioni e interazioni sociali; età e famiglia; lavoro, attività commerciali ed economia; inventari, contenitori e capacità di trasporto; abitazioni, affitti e utenze; meteo e transizioni; strade, veicoli, traffico e chiusure; trasporto pubblico con coincidenze, tariffe, pass e interruzioni; snapshot, migrazioni e salvataggi locali con checksum, backup e autosave.

Per i dettagli effettivi fare riferimento al codice e ai test in prototype/reference_sim/, non a questa sintesi.

## Cosa NON è ancora realizzato

- motore definitivo scelto e progetto di produzione;
- mondo 3D, personaggio giocabile, camera, animazioni, audio e UI integrati;
- collegamento di produzione tra motore e kernel;
- streaming regionale e LOD di simulazione in produzione;
- pacchetti Windows/Android;
- benchmark su dispositivi fisici e qualificazione termica;
- vertical slice 3D giocabile.

## Prossime priorità consigliate

1. Definire il confine d'integrazione tra motore e kernel, ownership dello stato, API/event bridge e determinismo, senza scegliere prematuramente il motore.
2. Preparare una piccola slice tecnica 3D e un workload benchmark ripetibile per Windows e Android.
3. Approfondire la pianificazione NPC: piani interrompibili, provenienza di conoscenze/memorie, ripianificazione e test di lunga durata.
4. Rafforzare i salvataggi con test d'interruzione processo, disco pieno, durabilità directory e recupero specifico per piattaforma.
5. Aggiornare backlog, requisiti, decision log, matrice di validazione e rapporti di test in modo coerente.

Il backlog corrente e le dipendenze hanno precedenza nel decidere l'ordine concreto: [docs/28_IMPLEMENTATION_BACKLOG.md](docs/28_IMPLEMENTATION_BACKLOG.md).

## Fonti di verità e ordine di lettura

1. [Decision log](docs/06_DECISION_LOG.md): decisioni approvate, proposte e questioni aperte.
2. [Requirements](docs/05_REQUIREMENTS.md) e [accepted questionnaire baseline](docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md): requisiti del proprietario.
3. [Technical architecture](docs/07_TECHNICAL_ARCHITECTURE.md), [engine evaluation](docs/34_ENGINE_EVALUATION_AND_TECHNICAL_SPIKES.md) e [benchmark execution plan](docs/73_ENGINE_BENCHMARK_EXECUTION_PLAN.md).
4. [Implementation backlog](docs/28_IMPLEMENTATION_BACKLOG.md) e [validation matrix](docs/29_VALIDATION_MATRIX.md).
5. [Reference prototype README](prototype/reference_sim/README.md), codice e test.
6. [Reference prototype test report](docs/36_REFERENCE_PROTOTYPE_TEST_REPORT.md).
7. [Benchmark guide](benchmarks/README.md) e [report template](benchmarks/REPORT_TEMPLATE.md).

Questa pagina e project-state.json aiutano a orientarsi, ma non sostituiscono le specifiche dettagliate né prevalgono sulle decisioni esplicite.

## Comandi standard

Da root della repository, eseguire:

    python scripts/validate_project_integrity.py
    cd prototype/reference_sim
    PYTHONPATH=src python -m unittest discover -s tests -v
    python run_demo.py

Su Windows PowerShell, per la suite:

    $env:PYTHONPATH = "src"
    python -m unittest discover -s tests -v

## Procedura per ogni ripresa

- Verificare lo stato live della repository prima di agire.
- Individuare una singola unità di lavoro ad alto valore dal backlog.
- Leggere i file e i test interessati prima di modificarli.
- Definire prima il comportamento atteso e i test; poi implementare.
- Eseguire integrity check e suite completa; correggere ogni regressione.
- Aggiornare la documentazione e questo handoff solo quando cambia lo stato operativo.
- Committare direttamente su main.
- Controllare il commit finale e attendere la CI sullo SHA esatto; non dichiarare successo mentre è ancora in esecuzione.
- Lasciare la repository in uno stato che una nuova chat possa comprendere senza spiegazioni esterne.


## Latest engineering continuation note

The reference SaveStore now requests POSIX directory-entry durability after `os.replace`. Run #213 verified 377 tests on Ubuntu and 376 plus one intentional skip on Windows across CPython 3.11–3.15. Fault injection covers ENOSPC before replacement, process exit before replacement, process exit after replacement but before directory fsync, and a directory-fsync error after replacement. This does not establish physical power-loss safety. Remaining persistence work: network-filesystem semantics, Windows/Android storage qualification and player-facing slot UI.


## SaveStore fault-injection continuation

The SaveStore suite now includes deterministic ENOSPC injection during temporary-file fsync (old primary preserved, temp removed), abrupt subprocess exit after file fsync but before atomic replacement (old primary remains valid; orphan temp is ignored), and directory-fsync failure after `os.replace` (caller receives the I/O error while the new primary is already committed and loadable). Automatic orphan-temp deletion was subsequently implemented after cross-process locking: cleanup now matches only SaveStore-generated primary and backup temp names while holding the same exclusive lock. New tests preserve unrelated/malformed temp files and cover automatic cleanup on save. These tests are software fault injection, not physical power-loss qualification. Remaining gates are network-filesystem semantics, Windows/Android storage qualification and player-facing slot UI.


## Additional SaveStore interruption boundary

A fourth new fault-injection regression terminates a subprocess immediately after `os.replace` and before directory fsync. It verifies that the new primary remains loadable and that the previous generation remains recoverable from the backup. The expanded suite inventory is 377 tests (327 kernel, 28 save-store, 22 scenario); this latest addition awaits exact-SHA CI. This still does not simulate physical power loss or establish platform-level storage guarantees.


## Latest exact-SHA handoff

The current verified implementation commit is `373d13e4afc10e19d3b7c97b304679536fdc1339`. CI run #216 and CodeQL run #25 both completed successfully on that exact SHA. CI: 378 Ubuntu passes; 377 Windows passes and one intentional filesystem-specific skip. The 29 SaveStore tests include four fault-injection boundaries and cross-process writer serialization. The engine remains OPEN; Unreal Engine 5.9 remains PROPOSED only. Keep the remaining concurrency and platform durability work separate from claims about production crash safety.


## Cross-process SaveStore writer policy

SaveStore now serializes save, autosave, load, list and delete operations across processes using a persistent `.save-store.lock` file and native OS advisory locks (`fcntl.flock` on POSIX; `msvcrt.locking` on Windows). The OS releases the lock when a process exits; the lock file remains intentionally. A regression launches two overlapping subprocess writers and asserts sequential generation advancement plus a valid previous-generation backup. The expanded suite then contained 378 tests (327 kernel, 29 save-store, 22 scenario); this passed in CI #216 on the exact SHA. Network filesystems that do not honor advisory locks are not qualified. Safe stale-temp reclamation has since been implemented under the same lock, with two new tests awaiting exact-SHA CI.


## Locked orphan-temp reclamation — current continuation

The SaveStore now exposes `cleanup_orphaned_temps()` and automatically invokes the same cleanup before each save/autosave. It acquires the existing cross-process exclusive lock, removes only (a) primary-write temps matching `.<slot>.<8-character-token>.tmp` and (b) interrupted backup copies matching `<slot>.json.bak.tmp`, skips symlinks, and leaves unrelated or malformed `.tmp` files untouched. No age heuristic is needed for cooperating processes because an active writer holds the lock for the entire write. This is not safe against external writers that bypass SaveStore and is not qualified on network filesystems.

CI #227 and CodeQL #36 completed successfully on exact implementation SHA `638eb71b2bfb4d709f148b2d9bc4894136948474`. The 380-test suite passed on all 10 CPython 3.11–3.15 × Ubuntu/Windows jobs: Ubuntu 380/380; Windows 379 passed plus one intentional case-filesystem skip. The two orphan-temp cleanup regressions are VERIFIED. CodeQL completed for Python and GitHub Actions; alert triage was not independently reviewed. The engine remains OPEN and Unreal Engine 5.9 remains PROPOSED only.


## Latest verified continuation — 2026-12-20

Implementation SHA: `638eb71b2bfb4d709f148b2d9bc4894136948474`. CI #227: https://github.com/progliodario/game-design-masterplan/actions/runs/50574286574. CodeQL #36: https://github.com/progliodario/game-design-masterplan/actions/runs/50574286546. The current 380-test suite (327 kernel, 31 SaveStore, 22 scenario) passed across CPython 3.11–3.15 on Ubuntu and Windows (10/10 jobs); Ubuntu 380 passed, Windows 379 passed plus one intentional case-filesystem skip. Safe orphan-temp reclamation is implemented and verified. This is not physical power-loss or network-filesystem qualification. The engine remains OPEN; Unreal Engine 5.9 remains PROPOSED only.
