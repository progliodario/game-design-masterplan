# LIFE SIMULATION WORLD — Godot production project

**Ruolo:** gioco 3D reale in produzione. Questo progetto non è un mockup del kernel e non deve diventare un semplice simulatore di un singolo quartiere: il distretto attuale è la prima area di prototipazione per la visione open-world descritta in [PROJECT_COMPASS.md](../../PROJECT_COMPASS.md).

## Stato attuale

- Engine: Godot 4.8-stable Standard/GDScript, scelta provvisoria DEC-047.
- Target: Windows e Android; single-player offline; zero-spend.
- Scene: distretto procedurale con strada, piazza, parco, edificio residenziale, interno di casa e arredi.
- Player: CharacterBody3D, camera third-person spring arm, collisione, movimento, sprint/salto, touch controls e umanoide procedurale con idle/walk/run/jump.
- NPC: Luca con modello umanoide, activity/nameplate, schedule e route graph letti da snapshot kernel; l'attore segue l'active_journey autorevole, non un waypoint fittizio. Sono presenti primi comandi sociali.
- Interazioni: porta, sofa, kitchen, shower, bed, job board, Market e Luca.
- Ambiente: clock kernel proiettato su daylight/night, sole e lampioni; parco con vegetazione/landmark.
- HUD: clock/NPC/needs status, prompt, feedback, pausa, menu multi-slot e Market con acquisto/consumo e contratto/turno di lavoro; controlli touch responsive.
- Player: Person kernel-authoritative con stable ID, presenza, needs/energy, wallet/ledger, inventario, Market e WorkTask. Il ciclo assistente Market copre accettazione, task 60 minuti, progressione a tranche, pausa/ripresa, submission e payroll exactly-once.
- Save: Godot #122 verifica via API pubbliche `save_game`/`load_game` il round-trip del kernel durante WorkTask attivo (30/60 minuti e saldo invariato). HEAD d66855c mette il file host in staging .pending, attende SaveStore e finalizza con rename; resta una finestra di crash tra le due scritture e la piena unificazione di transform/door/player.

## Acceptance exact-SHA verificata

- Godot workflow [#122](https://github.com/progliodario/game-design-masterplan/actions/runs/51925118401), gameplay SHA `e52b4d21de9ac530ef6e0c4ad70184bacd2f480b`: Linux headless gameplay/save-load/SimulationBridge smoke passed, including public `save_game`/`load_game` round-trip during active WorkTask (restore 30/60 minutes and unchanged balance); Windows development export and Android arm64 debug APK export passed.
- CPython Android runtime/AAR workflow [#77](https://github.com/progliodario/game-design-masterplan/actions/runs/51925118443) passed on the same SHA.
- Current HEAD `d66855c8abe21b72da2b82104e72f5a11a5dd696`: Fast [#235](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372101) and CodeQL [#668](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372144) passed. Godot [#124](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372186) Linux smoke and Windows export passed; Android APK awaits same-SHA CPython AAR [#79](https://github.com/progliodario/game-design-masterplan/actions/runs/51926372175).
- Reference full matrix #655 (584 tests), Fast #226 and CodeQL #659 passed on separate reference source SHA `a92db9c70f742677e7f65f4366d34cc32effb8c3`.
- APK export is not proof of installation, runtime command bridge, SaveStore lifecycle, save/load, rendering or performance on a physical Android device.

## Architettura e limiti

`simulation_bridge_client.gd` parla con il sidecar Windows o con il singleton Android `LifeSimulationAndroidKernel`. `simulation_host.py` è il dispatcher condiviso; `SimulationBridge`/ `SimulationPersistence` mantengono le regole e i dati kernel. Non aggiungere logica di dominio in GDScript se esiste già nel kernel.

Il mondo demo contiene Ada, Luca e Marta; il sidecar aggiunge una Person distinta `player-protagonist`, preservata da SaveStore e reintegrata nei vecchi slot. Il client Godot mappa la posizione alla route anchor più vicina e invia `register_presence`; prima del comando sociale a Luca aggiorna la presenza del vero attore. Needs, wallet, job shift e transform visuale restano separati: devono essere collegati con una migrazione esplicita, senza duplicare la simulazione.

## Checkpoint exact-SHA corrente — 2026-12-25

- CodeQL #604 è passato sullo SHA `f928f375cf4cedc18ec73f78f8f48a4dc27fe02c` (Python + GitHub Actions).
- Fast #171 e reference matrix #643 sullo stesso SHA si sono fermati al controllo `SESSION_START.md`: inventario sorgente 578, mentre `project-state.json` dichiarava 576. Nessuna suite è stata eseguita da quei due run; inventario e snapshot sono ora riallineati.
- Godot smoke #83 è pending e Android embedded CPython #38 è in progress sullo SHA f928f375. Non dichiarare APK Android o device acceptance pass.

## Stato delle verifiche storiche — checkpoint 2026-12-25

- Godot workflow #57 sullo SHA `697df2c100f499829cbf6a15fa2368329a18162c`: import editor è arrivato al gameplay smoke; il smoke Linux e Windows sono falliti perché tre chiamate `_add_interactable_box` erano finite a livello di class invece che indentate in `_build_house()`. Il job Android APK dello stesso workflow è riuscito; il workflow CPython embedded #29 sullo stesso SHA è riuscito. Questi successi provano i rispettivi packaging/build, non che il gioco avvii o funzioni sul telefono.
- La correzione di indentazione è inclusa nel batch repository che segue; è **in attesa di un nuovo workflow exact-SHA**. Non dichiarare il parser risolto/verificato prima del job.
- Precedenti round-trip Linux/Windows hanno coperto clock, nearby, SaveStore, idempotenza comandi e ciclo di vita Windows sidecar su SHA precedenti. Un vecchio smoke verde non certifica il nuovo SHA.
- Lo screenshot Android osservato dal proprietario con testo `Kernel CPython Android collegato.` è prova parziale di una sessione non associata con certezza a uno specifico artefatto CI. Non certifica installazione ripetibile, comandi, SaveStore, lifecycle, frame-rate o termiche.

## Aprire ed eseguire

Toolchain fissata in `engine-version.txt`. Aprire `project.godot` con Godot 4.8-stable Standard. Dalla root repository:

```bash
godot --headless --editor --path production/godot --quit-after 5
godot --headless --path production/godot --script res://tests/headless_smoke.gd
```

La pipeline di release prototipale è `.github/workflows/godot-game-smoke.yml`. Usare i job sullo stesso SHA e leggere il risultato di ogni job. L'export non sostituisce un playtest GUI.

## Controlli

| Azione | Windows | Android |
|---|---|---|
| Muovi | WASD/frecce | Pad direzionale |
| Guarda | Mouse | Trascina sul lato destro |
| Corri | Shift | Pulsante sprint |
| Salta | Space | SALTA |
| Interagisci | E | USA |
| Pausa | Esc | Pulsante pausa |
| Salva/carica | F5/F9 o menu | Menu pausa |

## Priorità di implementazione

1. Far passare import/smoke su SHA corrente.
2. Unificare il protagonista con una Person kernel-authoritative (identity, needs, wallet, ledger, work, inventory, relationship).
3. Portare acquisti/inventario e social gameplay nel bridge già esistente.
4. Integrare giornata quotidiana e più NPC/luoghi senza duplicare regole.
5. Aumentare qualità 3D, animazione, audio e UI, quindi streaming/LOD.
6. Eseguire acceptance Android sullo stesso APK integrato e su device; profilare fisicamente i target.

Le bande orizzontali frammentate viste in uno screenshot Android restano un difetto non diagnosticato: raccogliere modello/GPU/OS, SHA APK, logcat e confrontare renderer Mobile/Compatibility prima di attribuirne la causa.


## Latest exact-SHA workflow checkpoint — 2026-12-25

- Godot workflow [#76](https://github.com/progliodario/game-design-masterplan/actions/runs/51720875376) is queued on HEAD `007e61b6e6f5535bc59a3b229a67ab6ff7b8d391`; import/gameplay smoke Linux, Windows export and Android APK results remain pending. The indentation correction in `main.gd::_build_house()` is included, but not yet verified by a completed smoke.
- Android embedded CPython workflow [#31](https://github.com/progliodario/game-design-masterplan/actions/runs/51720875392) is in progress on the same HEAD. The preceding run #30 failed dependency resolution because Maven Central returned HTTP 429 for `com.google.code.findbugs:jsr305:3.0.2`; this is a repository rate limit, not proof of a source compile defect or runtime failure. Device acceptance remains open.
- Reference CI [#641](https://github.com/progliodario/game-design-masterplan/actions/runs/51720313874), Fast validation [#155](https://github.com/progliodario/game-design-masterplan/actions/runs/51720313914) and CodeQL [#588](https://github.com/progliodario/game-design-masterplan/actions/runs/51720313845) passed on exact SHA `06467f6c869883b4018d4b8add541b8ae9a9a1e6`; the reference matrix ran 576 tests.
