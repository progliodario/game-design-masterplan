# CONTINUATION — LIFE SIMULATION WORLD

 > Handoff breve e sostituibile, non cronologia. La repository è la memoria durevole; non affidarti alla cronologia della chat o a conversazioni precedenti. Verificare sempre GitHub live e committare direttamente su main.

**Avvio nuova chat:** leggere `SESSION_START.md`, `PROJECT_COMPASS.md`, `AGENTS.md`, `project-state.json`; controllare HEAD e workflow live; poi seguire questo file e la roadmap. Prompt evergreen: `NEW_CHAT_PROMPT.md`.

## Direzione invariabile

Costruire il simulatore di vita 3D open world descritto in `PROJECT_COMPASS.md`. La vertical slice è un gate intermedio, non il prodotto finale. Release 1.0 resta il traguardo; non ridurre la visione.

## Stato verificato al checkpoint

- Repository: `progliodario/game-design-masterplan`, branch `main`; HEAD `d66855c8abe21b72da2b82104e72f5a11a5dd696`.
- Motore: Godot 4.8 Standard/GDScript provvisorio (DEC-047); Windows + Android; single-player/offline first; budget €0; decisioni tecniche interne delegate, nessuna richiesta di approvazione.
- Prototipo: distretto/casa, player humanoid/camera/movement/touch, HUD, clock/day-night, interazioni e Luca con schedule/route kernel-backed.
- Protagonista: Person kernel persistente distinta `player-protagonist`, presence, needs/energy, wallet/ledger, Market e WorkTask API revision 14. Il Market espone contratto assistente, turno 60 minuti, avanzamento, pausa/ripresa, submission e payroll exactly-once.
- **Godot #122** [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51925118401) su SHA `e52b4d21de9ac530ef6e0c4ad70184bacd2f480b`: Linux gameplay/save-load/SimulationBridge smoke, Windows export e Android arm64 APK pass. Lo smoke usa `save_game`/`load_game` pubblici mentre il WorkTask è attivo: salva a 30/60, avanza temporaneamente, ricarica e verifica 30/60 e saldo invariato.
- **CPython Android #77** [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51925118443) sullo stesso SHA e52b4d2.
- HEAD `d66855c`: `save_game` scrive la proiezione host in `.pending`, controlla gli errori, attende SaveStore kernel e finalizza il file con rename; F5/F9 passano da handler asincroni awaited.
- **Fast #235** [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372101) Ubuntu/Windows; **CodeQL #668** [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372144) sullo SHA d66855c.
- **Godot #124** [in corso](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372186): Linux headless smoke e Windows export pass; Android arm64 APK attende CPython AAR sullo stesso SHA.
- **CPython #79** [in corso/pending](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372175) sullo SHA d66855c. Non dichiarare APK #124 pass finché #79 e il job APK non sono entrambi conclusi.
- Reference suite: inventario 584 (519 kernel/bridge/domain, 43 SaveStore, 22 scenari). Full matrix #655, Fast #226 e CodeQL #659 passano insieme sullo SHA reference `a92db9c70f742677e7f65f4366d34cc32effb8c3`; non è una full matrix sul HEAD Godot d66855c, perché il kernel reference non è cambiato.
- Android device acceptance, Windows GUI playtest, install/upgrade, performance/termiche, rendering e audio restano non provati su hardware fisico.

## Prossimo task — ordine

1. Riconciliare live lo stato di Godot #124 e CPython #79. Se conclusi, aggiornare i dati exact-SHA; se falliti, leggere i log e correggere solo la causa provata.
2. Verificare il nuovo staging host/kernel in caso di crash tra commit SaveStore e rename host. La doppia scrittura non è una transazione atomica: valutare recovery marker/backup oppure rendere kernel il singolo record autorevole per i dati player.
3. Unificare posizione, orientamento, porta, identità, bisogni, wallet, inventario e WorkTask attraverso SimulationPersistence, con migrazione host v1 esplicita, backup/recovery e nessuna doppia authority.
4. Estendere acceptance Market/Work a fondi insufficienti, stock esaurito, capacità, errori bridge, retry idempotente, annullamento e restore.
5. Ampliare inventario/storage multi-prodotto e relazioni persistenti del protagonista, con UI e comandi kernel reali.
6. Ampliare presence oltre route-node starter con aree, interni, siti e passaggi espliciti, mantenendo ownership/travel invariants.
7. Integrare una giornata giocabile completa e poi chiudere la vertical slice secondo `PROJECT_COMPASS.md`.

## Vincoli e metodo

Non duplicare la simulazione di dominio in GDScript. Non confondere build AAR, export APK, avvio su dispositivo, test funzionali e profiling. Nessuna prova fisica inventata. Per cambi localizzati: test mirati e smoke target; matrice completa solo per modifiche kernel ad alto rischio/gate/release. Committare direttamente su main con expected SHA, niente PR, e verificare ogni run sullo SHA esatto. Aggiornare `project-state.json`, questo handoff, roadmap/backlog e rigenerare `SESSION_START.md` con `python scripts/project_snapshot.py --write`.

## Limite tecnico da non nascondere

Il file host e SaveStore kernel sono due scritture separate. Staging + rename protegge il file host da scritture parziali, ma non rende atomico il commit fra i due store: un crash dopo il salvataggio kernel e prima del rename host può lasciare slot disallineati. Il prossimo task deve affrontare esplicitamente questa finestra, non dichiarare la persistenza perfettamente unificata.
