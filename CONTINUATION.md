# CONTINUATION — LIFE SIMULATION WORLD

> Handoff breve e sostituibile, non cronologia. La repository è la memoria durevole; non affidarti alla sola cronologia della chat.

**Avvio nuova chat:** `SESSION_START.md` → `PROJECT_COMPASS.md` → `AGENTS.md` → `project-state.json`; controlla poi GitHub live. Il prompt evergreen per le nuove sessioni è `NEW_CHAT_PROMPT.md`.

## Direzione invariabile

Costruire il simulatore di vita 3D open world descritto in `PROJECT_COMPASS.md`. La vertical slice è una prova intermedia, non il prodotto finale; non ridurre la promessa della release 1.0 per inerzia.

## Stato di ripresa corrente

- Motore: Godot 4.8 Standard/GDScript provvisorio (DEC-047); Windows + Android; single-player/offline first; budget €0.
- Prototipo 3D: distretto/casa, player humanoid/camera/movement/touch, HUD, clock/day-night, interazioni e Luca con schedule/route kernel-backed.
- Il protagonista ora ha una Person kernel persistente distinta: `player-protagonist`. Il sidecar la crea, la conserva nei salvataggi SimulationPersistence e reintegra una sola volta i vecchi slot senza sovrascrivere i dati presenti.
- Godot sincronizza la posizione del protagonista col nodo di quartiere più vicino tramite comando `register_presence`; il kernel valida ID e route-node, blocca modifiche durante un viaggio attivo, registra un evento e rende i retry idempotenti. L'interazione in persona con Luca è attribuita al player e sincronizza la presenza prima del comando sociale.
- Restano incompleti: needs/energy, wallet/ledger, work task, inventario, relazioni complete e transform/appearance persistenti del protagonista. Bisogna eliminare il doppio sistema host-side di bisogni e turno lavoro solo dopo aver collegato le azioni kernel.
- CodeQL #604 è passato su SHA `f928f375cf4cedc18ec73f78f8f48a4dc27fe02c`. Fast #171 e matrix #643 sullo stesso SHA si sono fermati prima dei test perché il conteggio in project-state/SESSION_START era ancora 576 invece dell'inventario reale 578; state e snapshot sono stati riallineati in questo aggiornamento. Fast #170 è passata su entrambi gli OS sullo SHA precedente `5054d1b6fdd0adafaf3f5deb67f60e6f7445a993`; matrix #642 ha passato 576 test sullo SHA `25a7ee99b3c02c8f0332252ba21a69410cf21cc9`.
- Godot smoke #83 è pending e Android embedded CPython #38 è in progress sullo SHA f928f375. Non dichiarare gameplay smoke, APK Android o device acceptance pass prima dei risultati dei job pertinenti.
- Storico Android: CPython runtime/AAR #33 riuscito sullo SHA c788ffa; Godot APK export #77 fallito perché Gradle non ha risolto il marker plugin Kotlin 2.1.21. Il fallimento non prova un difetto del codice Kotlin/JNI.

## Prossimo task

1. Verificare che project snapshot, inventario 578 e stato repository siano coerenti; poi controllare i workflow avviati sul nuovo commit e i rispettivi job.
2. Integrare needs/energy kernel-authoritative, far leggere al HUD il read model Person e rimuovere il decay duplicato in main.gd.
3. Collegare wallet/ledger, acquisti e consumi a transazioni kernel-authoritative; poi collegare il lavoro a Job/WorkTask e pagamento exactly-once.
4. Unificare save/load della trasformazione/appearance Godot con gli slot SimulationPersistence.
5. Completare una giornata giocabile integrata, poi vertical slice secondo PROJECT_COMPASS e backlog, mantenendo intatto l'ambito della release 1.0.

## Limiti aperti

L'anchor mapping è una suddivisione coarse del distretto starter, non simulazione continua delle coordinate o pathfinding del player; va esteso quando il mondo navigabile si espande. Android device acceptance, APK export, GUI playtest Windows, profiling/termiche, streaming/LOD, asset pipeline e qualità audio/animazioni restano aperti. Le bande grafiche Android non sono diagnosticate: non attribuire cause senza riproduzione, modello/GPU/OS, SHA APK e logcat.

## Regole di sessione

Lavorare in batch coerenti, privilegiare il gioco di produzione secondo DEC-046, usare test mirati per modifiche circoscritte e matrice completa per cambi kernel ad alto rischio. Tutte le modifiche si committano direttamente su main con expected SHA, senza dipendere da conversazioni precedenti o da PR. Non dichiarare successi senza job conclusi. Aggiornare `project-state.json`, `CONTINUATION.md` e rigenerare `SESSION_START.md` tramite `python scripts/project_snapshot.py --write`.

## Migrazione bisogni player

- `adjust_needs` valida l'intero delta map prima di mutare, limita a 0–100 e aggiorna la proiezione `Person.energy`; il bridge lo espone come comando con receipt idempotente.
- Godot legge `read_person` per aggiornare il PlayerStatus HUD e usa i comandi kernel per sleep/shower/relax; il clock connesso non applica più il decadimento needs host-side una seconda volta.
- Pasti e turni lavoro sono rifiutati in modalità connessa finché wallet/ledger e Job/WorkTask/payroll non sono integrati. Il vecchio sistema resta solo per fallback offline.
- L'inventario attuale è 580 test functions (515 kernel, 43 SaveStore, 22 scenari); l'ultima full matrix superata resta #642 con 576 test, non ancora una verifica completa dei quattro nuovi test player.
