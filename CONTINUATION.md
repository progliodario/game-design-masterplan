# CONTINUATION — LIFE SIMULATION WORLD

> Handoff breve e sostituibile, non cronologia. La repository è la memoria durevole: non affidarti alla cronologia della chat o alle conversazioni precedenti.

**Avvio nuova chat:** `SESSION_START.md` → `PROJECT_COMPASS.md` → `AGENTS.md` → `project-state.json`; controlla poi GitHub live. Il prompt evergreen è `NEW_CHAT_PROMPT.md`. Non rileggere l'intera repository o tutti i 76 documenti numerati.

## Direzione invariabile

Costruire il grande simulatore di vita 3D open world descritto in `PROJECT_COMPASS.md`. La vertical slice è una prova intermedia, non il prodotto finale. La release 1.0 deve realizzare una parte sostanziale e coerente della visione: non restringere silenziosamente requisiti o libertà di gioco.

## Stato di ripresa corrente

- Motore provvisorio: Godot 4.8 Standard/GDScript (DEC-047); target Windows + Android; single-player/offline first; €0.
- Prototipo 3D esistente: distretto/casa/interazioni, player umanoide e animazioni di base, camera/movement/touch, HUD, clock/day-night, Luca con schedule/route kernel-backed, ciclo bisogni/casa/lavoro ancora host-side.
- Limite architetturale maggiore: il protagonista Godot non è ancora una Persona autorevole del kernel. Identità, needs, wallet/ledger, work task, inventory, relazioni e save del player devono essere unificati senza duplicare la simulazione.
- L'ultimo Godot workflow osservato (#57, SHA `697df2c100f499829cbf6a15fa2368329a18162c`) ha fallito i gameplay smoke Linux/Windows per tre chiamate di interazione non indentate in `main.gd::_build_house()`. Il job APK Android dello stesso workflow è passato; il workflow CPython embedded #29 sullo stesso SHA è passato. Correzione d'indentazione inclusa nel batch attuale; nuovo exact-SHA smoke ancora da verificare.
- Il full reference matrix #635 (566 test) e CodeQL #465 sono baseline storiche sullo SHA `0c27720ae58099f250400fa07a403a51d2bba09b`. Il source inventory ha 576 test function, non equivale a 576 test eseguiti in full CI.
- Il player needs/wallet/turno locale non è kernel-authoritative. Non costruire sopra questa duplicazione.

## Prossimo task

1. Verificare su nuovo SHA: Godot 4.8 editor import e gameplay smoke Linux/Windows, Windows export e Android APK job. Correggere eventuali regressioni dai log.
2. Integrare un'identità Person per il protagonista e read/command path autorevole per posizione, clock/needs, soldi e lavoro.
3. Collegare acquisti/inventario e social gameplay al player; save/load tramite SimulationPersistence senza doppio stato host/kernel.

## Limiti aperti

Android device acceptance, runtime init/handshake/clock/person/social/SaveStore/touch/lifecycle, bande grafiche frammentate non diagnosticate, GUI playtest Windows, profiling/termiche, streaming/LOD, asset pipeline e qualità audio/animazioni. Un APK export non dimostra runtime sul device. Non attribuire cause ai difetti grafici senza riproduzione.

## Regole di sessione

Un batch di ricognizione live, un batch di implementazione produzione, test mirati, un commit e un solo controllo CI sensato. Nessun polling ripetuto e nessuna affermazione di lavoro in background. Le modifiche si committano direttamente su main con expected SHA. Reportare output, SHA, test/job reali e prossimo task. Aggiorna `project-state.json`; rigenera `SESSION_START.md` con `python scripts/project_snapshot.py --write`.
