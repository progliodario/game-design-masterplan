# Production Validation Matrix — matrice di accettazione

Questa matrice distingue implementazione, prove automatiche, packaging e accettazione reale. I workflow vanno attribuiti sempre allo SHA esatto; nessun export equivale a runtime fisico o performance.

- API19 timed player actions: start_activity, duration, completion-time need relief/product consumption, home precondition for sleep/shower, current_activity sleep/rest hourly recovery, and serialized clock advancement. Godot #192 verifies the timed shower flow. Godot #196 on exact SHA `ca61331ea2c9122e218baf5da60ff26f0a7f73bf` verifies the `not_at_home` blocker explanation and return-home availability.
- Multi-resident social smoke: Godot #201 exact SHA `9ebc2a1d9288b9bb09d87a54ddfa583ce9131c08` passes Linux headless and Windows packaged export/sidecar smoke. It instantiates Luca/Ada/Marta from their kernel Person IDs, checks detached read models and kernel locations, opens each player's dialogue context, dispatches the selected greeting to the active target, verifies directional familiarity deltas, and confirms close/unpause. Android APK waits for CPython AAR #158 on the same SHA; physical-device acceptance remains open.

## 1. Livelli di prova

| Livello | Prova | Dimostra | Non dimostra |
|---|---|---|---|
| Domain/reference | Test Python mirati o matrice completa | Regole kernel, invarianti e regressioni coperte | UI o integrazione completa Godot |
| Repository integrity | Snapshot --check, validator, link/manifest checks | Coerenza documentale e strutturale | Gameplay |
| Godot import/smoke | Headless import e percorsi automatizzati | Scene/script importati, percorso smoke e save/load coperti | GUI e fruibilità manuale |
| Windows package | Export x86_64 con runtime/sidecar incluso | Artefatto costruito e lifecycle automatizzato coperto | Avvio su PC reale, controller o prestazioni |
| Android CPython AAR | Build AAR/ABI e inventory controllata | Runtime nativo e packaging AAR | AAR caricato su device |
| Android APK export | Gradle export con AAR dello stesso SHA | APK assemblato con dipendenze attese | Install, runtime, touch reale, rendering o termiche |
| Android device/emulator acceptance | Installare APK identificato su device/emulatore nominato; avvio, bridge, input, lifecycle e salvataggi | Runtime su quel target e percorsi esercitati | Prestazioni prolungate se non misurate separatamente |
| Windows GUI acceptance | Installare/avviare build identificata su PC nominato; giocare senza debug tooling | Usabilità/compatibilità manuale su quel profilo | Altri hardware |
| Performance/soak | Profiling ripetibile e sessioni prolungate su hardware identificato | Frame-time, memoria, termiche, batteria, stabilità misurati | Qualsiasi target non testato |

## 2. Smoke gameplay minimo

- Import Godot 4.8 su Linux/Windows e avvio scena di produzione.
- Movimento, camera, collisioni, input tastiera/mouse e touch, interazione/porta.
- Clock/day-night e routine kernel-backed di un NPC; il clock HUD legge l'ora dal kernel all'avvio e dopo ogni tick, con daylight/lampioni sincronizzati.
- Person player, needs, presence, Market/ledger, WorkTask/payroll.
- Inventario multi-contenitore: lista filtrata per edificio corrente, zaino, dispensa/armadio a casa e locker al Market; deposito/prelievo singolo e bulk, quantità, peso/capacità, pasti da dispensa e rifiuto accesso remoto.
- Interazione sociale co-locata e outcome letto dal kernel.
- Piano attività player: `read_activity_plan` viene aggiornato al cambio del quarto d'ora simulato e dopo le azioni; il bottone mostra solo una scelta disponibile e il controller rivaluta il piano prima del dispatch. Verificare anche la conversione dei relief numerici e l'omissione dei campi nullable `product_id`/`target_person_id`.
- Save/load slot, migrazione coperta e replay idempotente nei percorsi disponibili.

Lo smoke non accetta automaticamente una slice: serve una sessione end-to-end senza debug tools e con esito comprensibile.

## 3. Gate P1 — Scelte sociali, inventario e giornata

**Sociale**
- `read_social_context` restituisce DTO detached con relazioni direzionali e opzioni determinate dal kernel; lettura senza side effects.
- Godot mostra un pannello selezionabile per Luca; la disponibilità riflette co-location e trust reciproca dal kernel, non logica GDScript.
- La selezione viene rivalidata con una nuova lettura prima di inviare il comando; ricevute idempotenti e rifiuti di dominio restano distinti dagli errori di trasporto.
- Lo smoke headless apre il pannello reale, sceglie Saluta, verifica le variazioni direzionali via read model, mostra feedback e chiude/riprende il mondo.
- API18 storage: 3 test kernel/bridge + 1 host; API19 aggiunge 2 test kernel/bridge e un test host per attività temporizzate e home occupancy. Inventario 593 verificato da full matrix #712: Ubuntu 593 pass, Windows 592 pass + 1 skip intenzionale. Fast #341 e CodeQL #774 coprono lo SHA Godot successivo senza modifiche al reference kernel.
- Una scelta invia un comando bridge allowlisted; co-location, permessi, consenso e precondizioni sono verificati dal dominio.
- Esiti positivi, neutri e rifiuti sono rappresentati; niente punteggi o incrementi relazionali inventati in GDScript.
- Prima/dopo deriva da read model kernel; ripetere una richiesta non duplica gli effetti.
- La UI comunica outcome e ragione senza promettere informazioni che l'NPC non possiede.

**Inventario/storage**
- Visualizzare più prodotti e contenitori accessibili; quantità, unità, peso e capacità.
- Deposito/prelievo singolo e multiplo; permessi e ownership rispettati.
- Fondi/capacità/quantità non validi generano errori visibili e non lasciano stato parziale incoerente.
- Round-trip save/load conserva quantità e proprietà; retry idempotente non duplica oggetti.

**Giornata**
- Percorso ripetibile che include casa, spostamento, interazione/NPC, lavoro, reddito, Market/acquisto, consumo o deposito, clock e save/load.
- Gli esiti sono persistenti e la routine NPC non dipende dal menu aperto o dalla presenza del player.
- Bisogni creano trade-off comprensibili senza diventare grind punitivo.

## 4. Matrice Windows

| Area | Acceptance |
|---|---|
| Install/update | Installazione pulita, avvio, aggiornamento sopra build precedente e preservazione/migrazione salvataggi |
| Input/UI | Mouse/tastiera e controller se supportato; UI leggibile a risoluzioni/profili diversi |
| Gameplay | Sessione ordinaria, interazioni, NPC, lavoro, acquisti, inventario, socialità e salvataggi |
| Runtime | Sidecar CPython, handshake, timeout/error path, chiusura e riavvio |
| Robustezza | Soak, crash/restart, slot/migrazione, nessun blocco critico |

Godot #171 ha superato Windows x86_64 packaged development export/sidecar acceptance sullo SHA `d2f050e1c9dde20b0f668fe6efdee0f1a5bc6852`; non è acceptance GUI su PC reale.

## 5. Matrice Android

| Area | Acceptance |
|---|---|
| Package | APK arm64 contiene plugin/AAR/runtime corrispondente allo stesso commit |
| Install/update | Installazione, upgrade, preservazione/migrazione save e spazio app-private |
| Runtime | Plugin singleton, CPython init, handshake SimulationBridge, read/write comandi |
| Input/UI | Touch, tastiera/controller se supportati, layout/notch/orientamento e back/pause |
| Lifecycle | Pause/resume, rotazione se abilitata, background/foreground, process death e restore |
| Visual | Rendering del mondo/ombre/texture/UI senza bande o corruzioni riproducibili |
| Robustezza | SaveStore, errori storage, sessione prolungata, termiche e batteria |

AAR, APK e runtime/device sono gate distinti. CPython Android #127 e Godot #171 hanno superato AAR e APK arm64 sul gameplay SHA `d2f050e1c9dde20b0f668fe6efdee0f1a5bc6852`; nessuna acceptance fisica viene inferita.

## 6. Persistenza e recovery

- Verificare envelope v2, checksum, atomicità, backup, journal e lock cross-process.
- Fault-injection prima/durante/dopo scrittura, flush, sostituzione e cleanup; simulare crash e riavvio.
- Il record valido precedente deve restare recuperabile; nessuna cancellazione preventiva dell'unica copia buona.
- Corruzione/incompatibilità deve produrre errore e recovery espliciti, mai un falso “salvato”.
- Migrare fixture host v1; verificare più slot e autosave.
- Ripetere comandi con stessa idempotency key prima e dopo load; nessuna duplicazione di denaro, salari, consumi o trasferimenti.
- Estendere test a appearance e trasformazioni oggetti persistenti.

La simulazione dei crash in CI non sostituisce la qualifica di storage e lifecycle su device reale.

## 7. Vertical slice e 1.0

**Vertical slice:** un giorno end-to-end in quartiere denso; NPC autonomi; scelte sociali e conseguenze; lavoro/reddito, acquisti/consumi, inventario/storage; giorno/notte, meteo, accessi e almeno due modalità di mobilità giocabili; salvataggio e ripresa; UI/audio/animazioni coerenti.

**Release 1.0:** regione con più quartieri collegati (core urbano, residenziale/periferico e zona naturale/rurale), percorsi di vita multipli, società persistente, economia/abitazione/servizi, famiglia/cura introduttive, due modalità di mobilità, meteo e conseguenze, salvataggi qualificati, presentazione e supporto Windows/Android. Ogni requisito Q01–Q40 deve risultare incluso e provato, differito o rifiutato con motivazione.

## 8. Performance, qualità e contenuti

Registrare almeno:
- frame-time p50/p95/p99 e worst spikes; FPS medio da solo non basta;
- CPU/GPU e colli di bottiglia; RAM/VRAM e picchi durante streaming;
- tempi di avvio, caricamento, salvataggio, ripristino e cambio area;
- Android: frequenze, termiche, throttling, consumo batteria e memoria durante soak;
- densità NPC/oggetti e impostazioni grafiche per profilo hardware.

Ogni report indica device/CPU/GPU/RAM, OS/driver, build SHA, renderer, risoluzione, scena, durata, impostazioni, metodo e raw results. Non inventare target raggiunti. Accessibilità, leggibilità, localizzazione, audio e licenze sono acceptance di prodotto, non polish facoltativo di fine progetto.

## 9. Stato delle evidenze

- Prototipo gameplay: Godot #163 PASS sullo SHA 0c392a0e78bcbdd23e2452947acbc1ed5952adb7.
- CPython Android AAR: #118 PASS sul medesimo SHA; consumato dal job APK.
- Repository: Fast #289 e CodeQL #722 PASS sul HEAD precedente alla presente revisione, fd636ba23972f860120c58436176ca7ae4b5a8b2.
- Full reference matrix #676 (585 test/10 job) e CodeQL #719 PASS su df99985db4d8ee2d5373ed409b05fb7885dd0e65.
- Windows GUI, device Android, install/upgrade, lifecycle fisico, performance/soak e recovery storage fisico: OPEN.

IMPLEMENTED significa codice presente; VERIFIED significa criterio ripetibile superato su SHA/build dichiarato. CI e CodeQL non provano zero vulnerabilità né la qualità manuale. Un test su SHA precedente non certifica quello successivo.
