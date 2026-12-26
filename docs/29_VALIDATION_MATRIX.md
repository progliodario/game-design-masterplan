# Production Validation Matrix — matrice di accettazione

**Purpose:** misurare il gioco reale e i confini di simulazione. La suite del kernel di riferimento non sostituisce l'accettazione del progetto Godot.

## 1. Livelli di prova

| Livello | Che cosa prova | Che cosa non prova |
|---|---|---|
| Unit/reference tests | Regole di dominio Python | UI, grafica o input reali Godot |
| Godot headless import | Parsing, caricamento risorse e inizializzazione | Playtest manuale o prestazioni |
| Godot gameplay smoke | Comportamenti automatizzati selezionati su Linux/Windows CI | Esperienza completa o device fisico |
| Windows packaged export | Creazione e avvio del pacchetto target | Installazione/GUI/playtest su PC dell'utente |
| Android CPython/AAR build | Librerie native e plugin compilati | APK integrato o runtime in app |
| Android integrated APK | AAR, librerie, kernel e asset presenti nell'APK esatto | Inizializzazione CPython o gameplay su telefono |
| Android device acceptance | Plugin/runtime, comandi, persistenza, input e lifecycle sul device identificato | Qualifica prestazionale prolungata, salvo misurazione specifica |
| Performance qualification | Frame-time, memoria, termiche, streaming su hardware nominato | Compatibilità universale con altri device |

## 2. Smoke gameplay minimo

- Bootstrap: player, humanoid/animation, NPC, door, HUD e scena caricati.
- Movimento: input, collisioni, salto, sprint, camera e movimento effettivo.
- Touch: layout safe-area/aspect, pad direzionale, look drag, jump/sprint/interact/pause; rilascio input su focus-loss.
- Mondo: distretto, collisioni, interni e porte; giorno/notte e luci.
- Interazioni: porta, cucina, doccia, letto, divano, job board e NPC; esito e feedback corretti.
- NPC: identity, schedule, route graph/allowed modes, active journey, label e social command.
- Simulazione: clock senza doppio tick; read model e comandi detached/idempotenti.
- Persistenza: multi-slot, stato host e kernel, restore isolato, invalid slot rejection, SaveStore/autosave/recovery.
- Android: handshake, clock/person/nearby/social, SaveStore, pausa/ripresa, terminazione processo e riavvio.

Ogni smoke dichiara build, SHA, piattaforma, passi, expected/actual, log e risultato.

## 3. Matrice Windows

- Godot editor import Linux/Windows CI.
- Windows x86_64 export unsigned development.
- Avvio del pacchetto, CPython 3.14.11, sidecar ready-file/token, clock/nearby/command/save/load, shutdown/restart.
- Manual GUI: movement/camera/interactions, window/resolution, mouse capture, pause/resume.
- Install/upgrade, clean profile, long session, storage exhaustion, save recovery.
- Benchmark su hardware minimo/raccomandato e POI.

## 4. Matrice Android

- CPython 3.13 arm64 runtime build e plugin v2 Kotlin/JNI AAR.
- Gradle export APK dallo stesso commit e assert delle librerie native/stdlib/kernel assets.
- Installazione e avvio su emulatore/device; verifica singleton, runtime init, handshake e API parity.
- Player touch: movement/look/jump/sprint/interact, resize/orientation/safe areas.
- Clock, person, social command, needs, wallet, inventory, SaveStore slot round-trip.
- Pause/resume, force-stop/process death, relaunch, memory/storage e thermal soak.
- POCO F7 high reference; device minimo e mid-tier vanno identificati e testati separatamente.

Build/packaging e device runtime sono gate differenti. Lo screenshot con “Kernel CPython Android collegato” è evidenza parziale di una sessione, non identificazione dell'APK né acceptance completa.

## 5. Integrità della simulazione

- Stable IDs univoci e referenze non dangling.
- Actor Godot ricostruibile da stable domain IDs.
- Tutte le operazioni finanziarie atomiche, ledger reconciliato e retry idempotenti.
- Nessun doppio tick needs/clock per frame o trasporto.
- NPC senza omniscienza e conoscenza con provenance.
- Inventory/capacity/stock/household/property coerenti.
- Eventi causali per cambiamenti importanti.
- Access/consent/work preconditions prima della mutazione.
- Salvataggi vecchi migrabili senza duplicare denaro, item, persone o transazioni.

## 6. Persistenza e recovery

Test corpus: fresh world, player identity, NPC/social changes, work in progress, transaction in progress, inventory, property, changed objects, active journey, multiple slots, older schema, interrupted/corrupt save, low storage.

Accettazione: un errore non distrugge l'ultimo stato valido; slot manuali sono isolati; autosave rotation e backup sono ricostruibili; l'interfaccia comunica l'esito reale del salvataggio.

## 7. Performance, qualità visiva e contenuti

Registrare p50/p95/p99 frame-time, worst spikes, CPU/GPU frame-time, RAM, VRAM, asset footprint, streaming stalls, load/save time, temperature/throttling e battery where available. 60 fps richiede 16.67 ms/frame sustained; 30 fps 33.33 ms.

Ogni asset release ha ID, sorgente, autore, licenza, attribuzione, piattaforme, import settings e stato review. La grafica target è 3D ad alta qualità e scalabile; primitive meshes sono blockout/procedural placeholder finché non sono sostituite e revisionate.

## 8. Evidenza e promozione stato

`IMPLEMENTED` significa codice presente. `VERIFIED` significa test/acceptance ripetibile superato sullo SHA/build dichiarato. Per performance/device serve hardware nominato e report misurato. Il completamento di CI o CodeQL non equivale a zero vulnerabilità né a triage degli alert. Un test su SHA precedente non certifica quello successivo.
