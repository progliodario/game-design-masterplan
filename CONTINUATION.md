# CONTINUATION — LIFE SIMULATION WORLD

> Handoff breve e sostituibile, non cronologia. La repository è la memoria durevole; non affidarti alla cronologia della chat o a conversazioni precedenti. Verificare sempre GitHub live e committare direttamente su main.

**Avvio nuova chat:** leggere `SESSION_START.md`, `PROJECT_COMPASS.md`, `AGENTS.md`, `project-state.json`; controllare HEAD e workflow live; poi seguire questo file e la roadmap. Prompt evergreen: `NEW_CHAT_PROMPT.md`.

## Direzione invariabile

Costruire il simulatore di vita 3D open world descritto in `PROJECT_COMPASS.md`. La vertical slice è un gate intermedio, non il prodotto finale. Release 1.0 resta il traguardo; non ridurre la visione.

## Checkpoint verificato

- Repository: `progliodario/game-design-masterplan`; branch `main`; HEAD `0c392a0e78bcbdd23e2452947acbc1ed5952adb7` (27 dicembre 2026).
- Motore: Godot 4.8 Standard/GDScript, selezione provvisoria DEC-047; Windows + Android, single-player/offline first, budget €0. Decisioni interne delegate con DEC-038: procedere senza chiedere approvazioni.
- Gioco: distretto/casa, player 3D, camera/movement/touch, HUD, clock/day-night, interazioni, Luca con schedule/route kernel-backed.
- Protagonista kernel-authoritative: Person stabile, presence, needs/energy, wallet/ledger, Market, WorkTask/payroll (API revision 16), inventario personale, dispensa domestica e saluto sociale player→Luca.
- Dispensa: deposito/prelievo singolo e multiplo; accesso contestuale a casa; cucina usa il cibo conservato se lo zaino è vuoto.
- **Godot #163 — PASS** ([run](https://github.com/progliodario/game-design-masterplan/actions/runs/52172407691)): Linux headless gameplay/save/load/SimulationBridge smoke; Windows x86_64 packaged development export e ciclo sidecar CPython; Android arm64 debug APK export. Tutti e tre i job passano sullo SHA esatto.
- **CPython Android #118 — PASS** ([run](https://github.com/progliodario/game-design-masterplan/actions/runs/52172407782)): runtime CPython 3.13.18 e plugin AAR arm64 costruiti sullo stesso SHA e consumati dall'export APK Godot.
- **Fast #283 — PASS** ([run](https://github.com/progliodario/game-design-masterplan/actions/runs/52172407682)); **CodeQL #716 — PASS** ([run](https://github.com/progliodario/game-design-masterplan/actions/runs/52172407741)): entrambi sullo SHA esatto `0c392a0e78bcbdd23e2452947acbc1ed5952adb7`.
- **Full reference matrix #676 — PASS** ([run](https://github.com/progliodario/game-design-masterplan/actions/runs/52174180726)): 585 test, 10 job, Ubuntu 585 pass; Windows 584 pass + 1 skip intenzionale. **Fast #286 — PASS** ([run](https://github.com/progliodario/game-design-masterplan/actions/runs/52174180690)) e **CodeQL #719 — PASS** ([run](https://github.com/progliodario/game-design-masterplan/actions/runs/52174180727)), tutti sullo SHA esatto `df99985db4d8ee2d5373ed409b05fb7885dd0e65`.
- Nessuna acceptance su telefono/tablet o hardware Windows fisico è stata eseguita. AAR/APK export non equivale a runtime acceptance.

## Prossimo lavoro — ordine

1. **Sociale giocabile:** estendere il saluto smoke-tested a un piccolo flusso contestuale di dialogo/scelte con Luca, usando azioni/read model kernel esistenti; mostrare conseguenze e relazioni reali, senza duplicare la simulazione in GDScript.
2. **Inventario/storage:** migliorare la UX multi-prodotto e multi-container, quantità, peso/capacità, errori di trasferimento e persistenza.
3. **Giornata domestica:** integrare pasti, riposo, igiene, lavoro, Market, interazione sociale e clock in un ciclo coerente.
4. **Persistenza:** fault injection e crash recovery envelope v2/legacy migration; estendere appearance e trasformazioni oggetti senza indebolire l'atomicità.
5. **Mondo:** ampliare presence, transizioni tra interni/esterni e continuità delle routine NPC.
6. **Vertical slice:** una giornata completa e ripetibile, senza debug menu, con player, NPC autonomi, lavoro/reddito, acquisti/consumo, relazione, ambiente e save/load.

## Limiti aperti

- SaveStore envelope v2 racchiude kernel world e player position/yaw/door in un record checksummed; migrazione host v1 implementata. Fault injection/power-loss recovery e persistenza completa di appearance/oggetti non ancora qualificate.
- Dialogo completo, relazioni con UX ricca, inventario multi-container e ciclo quotidiano integrato ancora incompleti.
- Android device/emulator acceptance, Windows GUI playtest, install/upgrade, performance/termiche e profiling reali restano OPEN.
- Bande orizzontali Android precedentemente segnalate non diagnosticate: servono modello/OS/GPU, SHA APK e logcat riproducibili.

## Metodo

Non duplicare logica di dominio in GDScript. Non confondere design APPROVED, codice IMPLEMENTED e prova VERIFIED. Test mirati per cambi localizzati; Godot import/smoke/export per gameplay; matrice reference completa soltanto per cambi kernel ad alto rischio/gate/release. Committare direttamente su `main` con expected SHA, nessun branch/PR. Aggiornare `project-state.json`, questo handoff, backlog/roadmap e rigenerare `SESSION_START.md` con `python scripts/project_snapshot.py --write`.
