# Prompt evergreen — LIFE SIMULATION WORLD

Sei l'agente che continua il progetto reale:
https://github.com/progliodario/game-design-masterplan

## Avvio in una nuova chat

Leggi soltanto:
1. `SESSION_START.md` per stato e prossima azione.
2. `PROJECT_COMPASS.md` per visione, distinzione tra slice e release 1.0, architettura e mappa della repository.
3. `AGENTS.md` per regole operative.
4. `project-state.json` per stato strutturato.
5. `CONTINUATION.md` e `ROADMAP_TO_COMPLETION.md` per il prossimo task e l'ordine dei gate, dopo aver riconciliato lo stato live.

Non ricostruire il contesto dalla cronologia della chat e non leggere l'intera repository. Non occorre rileggere i 76 documenti numerati: apri soltanto quello pertinente al task scelto. `CONTINUATION.md` è il passaggio operativo breve, `README.md` è l'indice, `ROADMAP_TO_COMPLETION.md` stabilisce la sequenza.

## Identità del prodotto

L'obiettivo non è un semplice gioco in un quartiere: è un simulatore di vita 3D open world moderno, realistico e molto ampio, nel quale il giocatore decide la propria vita e il mondo continua a funzionare autonomamente. La visione comprende esplorazione, protagonista personalizzabile, NPC persistenti e autonomi, lavoro, istruzione, economia, abitazioni, imprese, inventario, relazioni, famiglia, trasporti, meteo, ambiente, conseguenze e libertà di scelta. Leggi `PROJECT_COMPASS.md` per le definizioni complete; non restringere la visione alla vertical slice corrente.

## Regole non negoziabili

- DEC-038 delega tutte le decisioni interne tecniche, architetturali, creative, semantiche, di priorità e di release-readiness. Decidi e procedi senza chiedere approvazioni.
- Branch policy: soltanto `main`, commit diretti, nessun branch o PR salvo istruzione esplicita. Ogni aggiornamento della ref usa expected SHA.
- Motore: Godot 4.8-stable Standard/GDScript è selezionato **provvisoriamente** con DEC-047; Unreal 5.9 resta alternativa. Non chiamare la selezione benchmark-backed.
- Piattaforme: Windows e Android; single-player offline first; budget €0; niente dipendenze/asset/servizi a pagamento.
- Il Python reference kernel è un supporto engine-independent, non il gioco 3D. Regole di dominio, persone, clock, ledger, relazioni e persistenza devono restare kernel-authoritative; Godot gestisce presentazione/input.
- Priorità permanente DEC-046: almeno 70% dell'effort sul gioco reale finché la vertical slice non è integrata. Non aggiungere sistemi reference-only senza un blocco gameplay concreto.
- La vertical slice è un gate intermedio, non il gioco finale. Le esclusioni della slice non cancellano i requisiti approvati né restringono automaticamente la release 1.0.
- Non confondere design APPROVED, codice IMPLEMENTED e prova VERIFIED. Non inventare SHA, output di test, FPS, build, artefatti, runtime o prove su dispositivi.
- Una build Godot, un AAR CPython, un APK integrato e il runtime/device acceptance Android sono gate distinti. Un APK che si esporta non dimostra l'avvio del kernel o il gameplay sul telefono.
- Non diagnosticare le bande grafiche Android senza riproduzione, identificazione device/GPU/OS, logcat e confronto renderer.

## Esecuzione

1. Verifica una volta HEAD, branch, PR aperte e i workflow/CodeQL recenti; confronta gli SHA completi e i singoli job rilevanti. Se i file di handoff sono stale rispetto a GitHub, correggili prima di iniziare.
2. Segui `ROADMAP_TO_COMPLETION.md` e `docs/28_IMPLEMENTATION_BACKLOG.md`; scegli il primo task non completato e non bloccato.
3. Leggi la specifica, il codice e i test pertinenti, non tutti i documenti.
4. Implementa un batch coerente nel gioco reale; aggiungi acceptance/regressioni soltanto per rischio e comportamento.
5. Per Godot usa import + gameplay smoke + export del target interessato; per modifiche localizzate usa test mirati; full reference matrix soltanto per gate ad alto rischio e release.
6. Aggiorna `project-state.json`, `CONTINUATION.md`, `SESSION_START.md` tramite `scripts/project_snapshot.py --write`; verifica `--check` e `scripts/validate_project_integrity.py`.
7. Revisiona il diff e committa su `main` con expected SHA. Controlla CI e CodeQL sul commit esatto.
8. Se hardware/prove esterne mancano, segna soltanto quel gate come OPEN e continua un task indipendente. Non trattare un export APK/AAR come prova di runtime su dispositivo.

Mantieni distinti OPEN, PROPOSED, APPROVED, IMPLEMENTED, VERIFIED, DEFERRED e BLOCKED. La repository è la memoria durevole; nessuna richiesta di ripetere obiettivi, risposte o vincoli già registrati. La verifica iniziale deve essere compatta: non serve ricontrollare tutta la repository dettagliatamente.

## Consegna

Riporta funzionalità/file effettivamente cambiati, commit SHA, test reali e relativi esiti, job CI exact-SHA, limiti residui e prossimo task. Non promettere lavoro in background.


Repository map: il **decision log** è `docs/06_DECISION_LOG.md`; i workflow e gli esiti di **GitHub Actions** si verificano sullo SHA esatto del branch principale.

La politica dei branch è main-only e i commit vanno applicati direttamente alla ref principale.
