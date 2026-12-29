# LIFE SIMULATION WORLD — Godot production project

**Ruolo:** gioco 3D reale in produzione. Questo progetto non è un mockup del kernel e non deve diventare un semplice simulatore di un singolo quartiere: il distretto attuale è la prima area di prototipazione per la visione open-world descritta in [PROJECT_COMPASS.md](../../PROJECT_COMPASS.md).

## Stato attuale

- Engine: Godot 4.8-stable Standard/GDScript, scelta provvisoria DEC-047.
- Target: Windows e Android; single-player offline; zero-spend.
- Scene: distretto procedurale con strada, piazza, parco, edificio residenziale, interno di casa e arredi.
- Player: CharacterBody3D, camera third-person spring arm, collisione, movimento, sprint/salto, touch controls e umanoide procedurale con idle/walk/run/jump.
- NPC: Luca con modello umanoide, activity/nameplate, schedule e route graph letti da snapshot kernel; l'attore segue l'active_journey autorevole, non un waypoint fittizio. Sono presenti primi comandi sociali.
- Interazioni: porta, sofa, kitchen, shower, bed, job board, Market e Luca.
- Ambiente: clock kernel proiettato su daylight/night, sole e lampioni; il clock HUD si aggiorna all'avvio e dopo ogni tick del kernel, mostrando HH:MM; parco con vegetazione/landmark.
- HUD: clock/NPC/needs status, prompt, feedback, pausa, menu multi-slot e Market con acquisto/consumo e contratto/turno di lavoro. Il planner attività espone i suggerimenti kernel-backed e spiega i requisiti mancanti di risorse/posizione in un riquadro separato, senza ingrandire lo status panel. Un nuovo pannello "Spunto per oggi" compone indicazioni facoltative da orologio, bisogni, attività e WorkTask già letti dal kernel; non crea missioni né regole di simulazione parallele. Controlli touch responsive.
- Player: Person kernel-authoritative con stable ID, presenza, needs/energy, wallet/ledger, inventario, Market e WorkTask. Il ciclo assistente Market copre accettazione, task da 60 minuti, progressione a tranche, pausa/ripresa, submission e payroll exactly-once. API18 aggiunge pannello inventario multi-contenitore con zaino, dispensa e armadio domestici e locker al Market, trasferimenti singoli/bulk, peso/capacità e pasti dalla dispensa. API19 aggiunge attività kernel-owned temporizzate per doccia, sonno, relax, consumo prodotti e progressione del lavoro; il planner contestuale HUD legge `read_activity_plan`, rivaluta il suggerimento al click e avvia l'attività tramite `start_activity`. Il protagonista è assegnato alla casa tramite il kernel con occupancy coerente.
- Social: pannello player→Luca/Ada/Marta con controller NPC parametrico, target ID dinamico, precondizioni co-location/fiducia lette dal kernel, comandi idempotenti, esiti/rifiuti e confronto prima/dopo delle relazioni direzionali. Il pannello mostra anche le ultime interazioni in presenza registrate da `read_memories`, filtrate sugli eventi di cui residente e protagonista risultano partecipanti; l’etichetta chiarisce che si tratta di un registro di eventi, non di prove di pensieri o comprensione. La generalizzazione data-driven a ulteriori residenti, branching narrativo e conseguenze sociali più profonde restano aperti.
- Save: SaveStore envelope v2 contiene kernel world e player position/yaw/door in un unico record checksummed; migrazione host v1 implementata. Fault-injection/power-loss recovery, multi-slot/autosave recovery qualification completa e persistenza totale di appearance/trasformazioni oggetti restano aperte.

## Acceptance exact-SHA verificata

- Godot workflow [#201](https://github.com/progliodario/game-design-masterplan/actions/runs/52418830485) and CPython Android runtime/AAR [#158](https://github.com/progliodario/game-design-masterplan/actions/runs/52418829511) both passed on exact gameplay SHA `9ebc2a1d9288b9bb09d87a54ddfa583ce9131c08`: Linux headless gameplay/save-load/social smoke (Luca/Ada/Marta), Windows x86_64 packaged export/sidecar smoke and Android arm64 APK export. Physical-device runtime acceptance remains open.
- Full reference matrix [#724](https://github.com/progliodario/game-design-masterplan/actions/runs/52420125406), Fast [#359](https://github.com/progliodario/game-design-masterplan/actions/runs/52420125433) and CodeQL [#793](https://github.com/progliodario/game-design-masterplan/actions/runs/52420125424) all passed on exact documentation/state SHA `b7fafbc6660c3156a17c25177a3ea82a082479c3` (593 tests/10 jobs).
- CI packaging/smoke results do not prove physical Android device runtime or performance.
- APK export is not proof of installation, runtime command bridge, SaveStore lifecycle, save/load, rendering or performance on a physical Android device.

## Architettura e limiti

`simulation_bridge_client.gd` parla con il sidecar Windows o con il singleton Android `LifeSimulationAndroidKernel`. `simulation_host.py` è il dispatcher condiviso; `SimulationBridge`/ `SimulationPersistence` mantengono le regole e i dati kernel. Non aggiungere logica di dominio in GDScript se esiste già nel kernel.

Il mondo demo contiene Ada, Luca e Marta; il sidecar aggiunge una Person distinta `player-protagonist`, preservata da SaveStore e reintegrata nei vecchi slot. Il client Godot mappa la posizione alla route anchor più vicina e invia `register_presence`; prima del comando sociale a Luca aggiorna la presenza del vero attore. Needs, wallet, job shift e transform visuale restano separati: devono essere collegati con una migrazione esplicita, senza duplicare la simulazione.

## Checkpoint storico — 2026-12-25 (superato)

I run e gli SHA riportati nel vecchio checkpoint di questa data sono conservati nel log storico sottostante e non rappresentano lo stato corrente. Per la baseline tecnica e le prove recenti usare le sezioni “Stato attuale” e “Acceptance exact-SHA verificata” e verificare sempre il commit corrente su GitHub.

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

1. Scelte di dialogo contestuali player↔Luca e feedback relazionale letto dal kernel; includere precondizioni, outcome e rifiuto senza logica di dominio locale.
2. UX inventario/storage completa su più prodotti e contenitori: quantità, peso/capacità, permessi, trasferimenti singoli/bulk, errori comprensibili e round-trip.
3. Giornata coerente che integri riposo, igiene, pasti, socialità, spostamenti, lavoro, Market e clock; onboarding e feedback su desktop/touch.
4. Fault injection/recovery SaveStore v2, ultimo slot valido, multi-slot/autosave, force-stop/restart, migrazione e idempotenza; persistenza appearance/oggetti.
5. Vertical slice integrata in quartiere denso; poi regione multi-quartiere 1.0, streaming/LOD e NPC persistenti.
6. Profiling e acceptance Windows/Android su hardware nominato; animazioni, audio, UI, accessibilità e localizzazione evolvono con la produzione.

Le bande orizzontali frammentate viste in uno screenshot Android restano un difetto non diagnosticato: raccogliere modello/GPU/OS, SHA APK e logcat prima di attribuirne la causa.

## Old workflow checkpoint — 2026-12-25 (archived)

The old queued/in-progress SHA and workflow references below have been superseded. They are retained only in repository history; use the current evidence and limitations above and reconcile GitHub Actions at the exact current HEAD.


## Player-selected social dialogue — API 17

The Godot HUD builds a modal conversation panel with selectable social actions. The Python kernel supplies action availability and relationship read models; the GDScript host only displays options, sends the chosen action and renders the refreshed outcome. The modal pauses world simulation while preserving HUD input. The headless acceptance smoke now opens the real panel, selects the greet option, checks asymmetric relationship deltas via a fresh kernel read, validates visible feedback and closes/unpauses. This new smoke and the API-17 reference tests require exact-SHA CI validation; they are not yet claimed as passing.
