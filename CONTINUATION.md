# CONTINUATION — LIFE SIMULATION WORLD

 > Handoff breve e sostituibile, non cronologia. La repository è la memoria durevole; non affidarti alla cronologia della chat o a conversazioni precedenti. Verificare sempre GitHub live e committare direttamente su main.

**Avvio nuova chat:** leggere `SESSION_START.md`, `PROJECT_COMPASS.md`, `AGENTS.md`, `project-state.json`; controllare HEAD e workflow live; poi seguire questo file e la roadmap. Prompt evergreen: `NEW_CHAT_PROMPT.md`.

## Direzione invariabile

Costruire il simulatore di vita 3D open world descritto in `PROJECT_COMPASS.md`. La vertical slice è un gate intermedio, non il prodotto finale. Release 1.0 resta il traguardo; non ridurre la visione.

## Stato verificato al checkpoint

- Repository: `progliodario/game-design-masterplan`, branch `main`; Latest fully verified docs checkpoint `40a384739743cd1ee20265bfbf61e82721f40a3b`; subsequent commits are documentation/state reconciliation only. Gameplay evidence SHA `d66855c8abe21b72da2b82104e72f5a11a5dd696`.
- Motore: Godot 4.8 Standard/GDScript provvisorio (DEC-047); Windows + Android; single-player/offline first; budget €0; decisioni tecniche interne delegate, nessuna richiesta di approvazione.
- Prototipo: distretto/casa, player humanoid/camera/movement/touch, HUD, clock/day-night, interazioni e Luca con schedule/route kernel-backed.
- Protagonista: Person kernel persistente distinta `player-protagonist`, presence, needs/energy, wallet/ledger, Market e WorkTask API revision 14. Il Market espone contratto assistente, turno 60 minuti, avanzamento, pausa/ripresa, submission e payroll exactly-once.
- **Godot #122** [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51925118401) su SHA `e52b4d21de9ac530ef6e0c4ad70184bacd2f480b`: Linux gameplay/save-load/SimulationBridge smoke, Windows export e Android arm64 APK pass. Lo smoke usa `save_game`/`load_game` pubblici mentre il WorkTask è attivo: salva a 30/60, avanza temporaneamente, ricarica e verifica 30/60 e saldo invariato.
- **CPython Android #77** [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51925118443) sullo stesso SHA e52b4d2.
- HEAD `d66855c`: `save_game` scrive la proiezione host in `.pending`, controlla gli errori, attende SaveStore kernel e finalizza il file con rename; F5/F9 passano da handler asincroni awaited.
- **Fast #235** [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372101) Ubuntu/Windows; **CodeQL #668** [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372144) sullo SHA d66855c.
- **Godot #124** [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372186): Linux headless smoke, Windows export e Android arm64 APK tutti pass sullo SHA gameplay d66855c.
- **CPython #79** [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372175) sullo stesso SHA d66855c.
- Reference suite: inventario 584 (519 kernel/bridge/domain, 43 SaveStore, 22 scenari). Full matrix #660 (584 test), Fast #238 e CodeQL #671 passano tutti sullo stesso docs HEAD `40a384739743cd1ee20265bfbf61e82721f40a3b` (Ubuntu 584, Windows 583 + uno skip intenzionale).
- Android device acceptance, Windows GUI playtest, install/upgrade, performance/termiche, rendering e audio restano non provati su hardware fisico.

## Prossimo task — ordine

1. Affrontare la finestra crash tra SaveStore kernel e rename host: recovery marker/journal e backup verificabili oppure un singolo record kernel-authoritative per posizione/porta/player.
2. Unificare posizione, orientamento, porta, identità, bisogni, wallet, inventario e WorkTask attraverso SimulationPersistence, con migrazione v1 esplicita e nessuna doppia authority.
3. Estendere acceptance Market/Work a fondi insufficienti, stock esaurito, capacità, errori bridge, retry idempotente, annullamento e restore.
4. Ampliare inventario/storage multi-prodotto e relazioni persistenti del protagonista, con UI e comandi kernel reali.
5. Ampliare presence oltre route-node starter con aree, interni, siti e passaggi espliciti, mantenendo ownership/travel invariants.
6. Integrare una giornata giocabile completa e poi chiudere la vertical slice secondo `PROJECT_COMPASS.md`.

## Vincoli e metodo

Non duplicare la simulazione di dominio in GDScript. Non confondere build AAR, export APK, avvio su dispositivo, test funzionali e profiling. Nessuna prova fisica inventata. Per cambi localizzati: test mirati e smoke target; matrice completa solo per modifiche kernel ad alto rischio/gate/release. Committare direttamente su main con expected SHA, niente PR, e verificare ogni run sullo SHA esatto. Aggiornare `project-state.json`, questo handoff, roadmap/backlog e rigenerare `SESSION_START.md` con `python scripts/project_snapshot.py --write`.

## Limite tecnico da non nascondere

Il file host e SaveStore kernel sono due scritture separate. Staging + rename protegge il file host da scritture parziali, ma non rende atomico il commit fra i due store: un crash dopo il salvataggio kernel e prima del rename host può lasciare slot disallineati. Il prossimo task deve affrontare esplicitamente questa finestra, non dichiarare la persistenza perfettamente unificata.
