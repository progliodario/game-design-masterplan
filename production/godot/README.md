# LIFE SIMULATION WORLD — Godot production project

**Ruolo:** gioco 3D reale in produzione. Questo progetto non è un mockup del kernel e non deve diventare un semplice simulatore di un singolo quartiere: il distretto attuale è la prima area di prototipazione per la visione open-world descritta in [PROJECT_COMPASS.md](../../PROJECT_COMPASS.md).

## Stato attuale

- Engine: Godot 4.8-stable Standard/GDScript, scelta provvisoria DEC-047.
- Target: Windows e Android; single-player offline; zero-spend.
- Scene: distretto procedurale con strada, piazza, parco, edificio residenziale, interno di casa e arredi.
- Player: CharacterBody3D, camera third-person spring arm, collisione, movimento, sprint/salto, touch controls e umanoide procedurale con idle/walk/run/jump.
- NPC: Luca con modello umanoide, activity/nameplate, schedule e route graph letti da snapshot kernel; l'attore segue l'active_journey autorevole, non un waypoint fittizio. Sono presenti primi comandi sociali.
- Interazioni: porta, sofa, kitchen, shower, bed, job board e Luca.
- Ambiente: clock kernel proiettato su daylight/night, sole e lampioni; parco con vegetazione/landmark.
- HUD: clock/NPC/needs status, prompt, feedback, pausa e menu multi-slot; controlli touch responsive.
- Player needs, €50 iniziali e turno da 30 minuti con paga di €40: **prototipo host-side non autorevole**, da sostituire/integrare con player Person, ledger e attività kernel.
- Save: il mondo kernel usa SimulationPersistence/SaveStore; transform/door e alcuni dati player restano in file host locale. Non è ancora un unico save autorevole del player.

## Architettura e limiti

`simulation_bridge_client.gd` parla con il sidecar Windows o con il singleton Android `LifeSimulationAndroidKernel`. `simulation_host.py` è il dispatcher condiviso; `SimulationBridge`/ `SimulationPersistence` mantengono le regole e i dati kernel. Non aggiungere logica di dominio in GDScript se esiste già nel kernel.

Il mondo demo di Python contiene Ada, Luca e Marta; il player Godot non è ancora un'entità Person con identità persistente. Le needs, il wallet e il job shift locali non vanno trattati come finiti o duplicati nel kernel senza un piano di migrazione.

## Stato verifica preciso al checkpoint 2026-12-25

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

- Godot workflow [#75](https://github.com/progliodario/game-design-masterplan/actions/runs/51719771536) on source SHA `81cb0ad2abd48512afd247ce0c763e0d8c72e7fa`: Linux gameplay smoke and Windows export are still in progress. Android APK job failed while waiting for the same-commit CPython AAR.
- Android embedded CPython workflow [#30](https://github.com/progliodario/game-design-masterplan/actions/runs/51719771544) failed dependency resolution: Maven Central returned HTTP 429 for `com.google.code.findbugs:jsr305:3.0.2`. This is a repository rate limit during download, not proof of a source compile defect or runtime failure. Retry when the dependency repository is responsive; device acceptance remains open.
- Reference CI [#641](https://github.com/progliodario/game-design-masterplan/actions/runs/51720313874), Fast validation [#155](https://github.com/progliodario/game-design-masterplan/actions/runs/51720313914) and CodeQL [#588](https://github.com/progliodario/game-design-masterplan/actions/runs/51720313845) passed on exact SHA `06467f6c869883b4018d4b8add541b8ae9a9a1e6`; the reference matrix ran 576 tests.
