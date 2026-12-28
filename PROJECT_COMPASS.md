# LIFE SIMULATION WORLD — Project Compass

> Documento operativo unico per capire il prodotto, i confini della release, l'architettura e lo stato verificato. In caso di conflitto: decision log e requisiti approvati definiscono il prodotto; codice/test e workflow definiscono ciò che è implementato e provato; questo documento e project-state.json ne sono la sintesi aggiornata.

## 1. Identità e promessa

**LIFE SIMULATION WORLD** è un simulatore di vita 3D open world contemporaneo, realistico e single-player. Il giocatore costruisce liberamente la propria vita: abitare, lavorare, studiare, esplorare, costruire relazioni e famiglie, gestire denaro e beni, viaggiare, fondare attività e affrontare conseguenze credibili. Non esiste una campagna criminale o una missione principale obbligatoria. Il mondo e i suoi abitanti proseguono autonomamente.

La promessa centrale non è una lista di sistemi: è una vita giocabile emergente in un mondo persistente, dove persone, luoghi, economia, tempo e ambiente si influenzano in modo causale. Il riferimento generale è la libertà di un sandbox open world come GTA, con la società e la quotidianità al centro anziché una trama criminale.

## 2. Visione, vertical slice e release 1.0

### Visione approvata

La baseline è il masterplan e il questionario Q01–Q40, con le precisazioni registrate per Q15, Q16, Q18, Q29 e Q34. Comprende un mondo molto ampio ispirato alla Terra con città, periferie, paesi, campagne, coste, montagne e aree industriali/naturali; protagonista personalizzabile; NPC autonomi e persistenti; relazioni sovrapposte, famiglie diverse e cura; istruzione, skill, professioni, economia, proprietà, imprese, servizi, trasporti, meteo, accessi e conseguenze sociali/economiche/legali.

Il tono è adulto e non moralistico. Le interazioni sessuali esplicite sono limitate a personaggi adulti e richiedono consenso esplicito, specifico, attuale e revocabile. Privacy e reazioni contestuali sono simulate senza un sistema morale universale.

“Possibilità quasi infinite” indica combinazioni emergenti di sistemi finiti, dati modulari, NPC autonomi, contenuti procedurali controllati e conseguenze persistenti; non una promessa letteralmente infinita.

### Vertical slice — prova intermedia

Un quartiere compatto e denso, una giornata significativa e ripetibile, persone e luoghi persistenti, attività economiche/sociali, ambiente, mobilità e salvataggi. Dimostra che i sistemi funzionano insieme. Le sue esclusioni sono temporanee e non cancellano la visione né lo scope 1.0. Specifica: [docs/13_VERTICAL_SLICE_SPEC.md](docs/13_VERTICAL_SLICE_SPEC.md).

### Release 1.0 — prima versione completa distribuibile

La 1.0 non si ferma a un solo quartiere: deve offrire una **regione esplorabile con più quartieri collegati**, un centro urbano denso, aree residenziali/periferiche e una zona naturale/rurale raggiungibile. Deve consentire diversi percorsi di vita giocabili (lavoro, formazione, relazioni, abitazione/economia, esplorazione/tempo libero), una società persistente di NPC nominati e background, dialoghi contestuali, relazioni/famiglia/cura introduttive, acquisti/servizi e costi abitativi, mobilità effettivamente giocabile in almeno due modalità, giorno/notte e meteo con effetti su alcune attività, conseguenze e salvataggi multipli/autosave/recovery qualificati. La presentazione deve essere coerente e completa per Windows e Android: direzione artistica, animazioni contestuali, audio, UI leggibile, accessibilità e localizzazione essenziali.

Il perimetro non viene definito inventando km² o popolazioni numeriche: dipende da densità, streaming/LOD, tempi di viaggio e misure su hardware nominato. In 1.0 alcune carriere saranno profonde e altre coperte da dati/simulazione aggregata; centinaia di professioni, un mondo planetario e ogni istituzione in piena profondità restano obiettivi successivi. La baseline Q01–Q40 rimane valida: ogni omissione dalla 1.0 va dichiarata DEFERRED/REJECTED con motivazione, non introdotta tacitamente.

Multiplayer e servizi online persistenti sono DEFERRED; la 1.0 è offline-first/single-player.

## 3. Principi di qualità e di sviluppo

- **Outcome-first:** ogni batch rende giocabile un'azione, una scelta o una conseguenza, non soltanto un sistema tecnico.
- **Causalità e leggibilità:** il gioco deve spiegare precondizioni ed esiti senza sostituire la simulazione con punteggi morali.
- **Autonomia NPC:** gli abitanti continuano le proprie routine senza dipendere dal giocatore; simulazione a livelli di dettaglio senza reset di stato.
- **Bisogni al servizio della scelta:** non trasformare la vita in una sequenza punitiva di barre da riempire; i bisogni introducono priorità e trade-off comprensibili.
- **Persistenza sicura:** l'ultimo stato valido deve sopravvivere a interruzioni e migrazioni; mai dichiarare salvataggio riuscito senza prova.
- **Performance e accessibilità precoci:** misurare frame-time e uso risorse durante prototipo/slice; UI, touch, leggibilità, audio e profili qualità si progettano fin dall'inizio.
- **Nessuna riduzione silenziosa:** ogni requisito approvato ha tracciabilità e stato esplicito.

## 4. Architettura e responsabilità

- **Gioco 3D:** production/godot — Godot 4.8 Standard/GDScript per rendering, input, camera, collisioni, animazioni, audio, scene, HUD e interazioni.
- **Simulazione autorevole:** prototype/reference_sim/src/lifesim — kernel Python per identità, clock, regole di dominio, entità, eventi causali, economia, NPC, relazioni, viaggi e persistenza. È reference kernel/test oracle engine-independent, non il gioco 3D.
- **Bridge:** docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md, production/godot/scripts/simulation_bridge_client.gd e production/godot/tools/simulation_host.py. Godot invia comandi validati e legge proiezioni detached; non deve replicare regole di dominio.
- **Persistenza:** SimulationPersistence + SaveStore possiedono snapshot, migrazioni, slot, checksum, backup e recovery. I dati puramente visuali possono stare nell'host solo se non diventano una seconda autorità.
- **Contenuti:** content/manifest.json registra provenienza e licenza. Il catalogo è intenzionalmente vuoto finché gli asset non sono realmente creati/importati e revisionati.
- **Android:** CPython 3.13 arm64 embedded tramite plugin Godot Android v2 Kotlin/JNI e Gradle/AAR; Windows usa CPython embedded/sidecar. Build AAR, export APK e runtime su device sono gate distinti.

**Vincolo fondamentale:** un solo mondo autorevole. Gli actor Godot rappresentano entità con ID stabili; il protagonista è una vera Person del kernel, non uno stato parallelo per bisogni, denaro, lavoro o inventario.

## 5. Decisioni tecniche

- Godot 4.8-stable Standard/GDScript è selezionato provvisoriamente con DEC-047 per il bootstrap e la produzione iniziale Windows/Android. Non è qualifica finale fondata su benchmark comparativi.
- Unreal Engine resta un'alternativa da rivalutare soltanto con workload equivalente, build pacchettizzate e dati reali.
- Godot Mobile renderer è una scelta provvisoria di portabilità, non una prova di qualità visiva o prestazioni.
- Obiettivo 1080p/60 fps su hardware di riferimento definito: target da misurare, non garanzia universale.
- Decisioni tecniche/creative/priorità interne sono delegate con DEC-038; documentare motivazione, alternative, rischi, reversibilità e verifiche in [docs/06_DECISION_LOG.md](docs/06_DECISION_LOG.md).
- Budget assoluto €0; niente asset, servizi, tool o dipendenze a pagamento.

## 6. Stato reale — evidenze verificate al 28 dicembre 2026

### Produzione Godot

Esiste un prototipo 3D con distretto/casa e interno, player umanoide, third-person controller/camera/collisioni, controlli tastiera e touch, HUD, clock/day-night, interazioni contestuali e NPC Luca con schedule/route kernel-backed. Il player è una Person persistente del kernel con presence e bisogni; sono integrati wallet/ledger, Market, acquisto/consumo, WorkTask e payroll exactly-once, inventario multi-contenitore API18 (zaino, dispensa/armadio domestici, locker Market), trasferimenti singoli/bulk, pasti dalla dispensa e pannello dialogo player→Luca kernel-backed. API19 modella doccia, sonno, relax, consumo e progressione del lavoro come attività con durata kernel-owned; il clock HUD, le routine NPC e i bisogni evolvono con il tempo simulato. Il protagonista ha home_id assegnato con occupancy coerente dal kernel.

API18 storage è verificato da full matrix #699 (591 test/10 job), Fast #316 e CodeQL #749 sullo SHA `cf943b598222ebc06fc5a022373a013553ec13d4`; Godot #171 ha superato Linux headless, Windows packaged e Android arm64 APK, con AAR CPython #127 sullo SHA gameplay `d2f050e1c9dde20b0f668fe6efdee0f1a5bc6852`. API19 aggiunge attività kernel-owned temporizzate, test di idempotenza e assegnazione home/occupancy; il source inventory sale a 593. La matrice #710 da 593 test, Fast #329 e CodeQL #762 sono PASS sullo SHA `f5c9ad4711e7843eb3a6d3e8e4fdf3749f344d0d`; Godot #181 ha superato smoke Linux API19 e Windows export. Android APK/AAR e acceptance fisica restano aperti. La giornata end-to-end, generalizzazione dialoghi e slice restano da realizzare. SaveStore envelope v2 include kernel world e player position/yaw/door in un record checksummed e migra host v1, ma fault injection, power-loss/crash recovery completo, appearance e tutte le trasformazioni degli oggetti restano da qualificare.

### Evidenza CI e limiti

- Ultimo checkpoint GitHub riconciliato prima della revisione documentale: main HEAD fd636ba23972f860120c58436176ca7ae4b5a8b2; in quel checkpoint solo branch main e zero PR aperte. I commit documentali successivi hanno avanzato main; verificarne sempre lo SHA esatto live.
- Fast #289 e CodeQL #722: PASS sul checkpoint repository precedente alla revisione documentale, SHA fd636ba23972f860120c58436176ca7ae4b5a8b2.
- Full matrix #676: 585 test/10 job e CodeQL #719: PASS sul precedente SHA df99985db4d8ee2d5373ed409b05fb7885dd0e65.
- Godot #163 e CPython Android #118: PASS sul gameplay SHA 0c392a0e78bcbdd23e2452947acbc1ed5952adb7, inclusi Linux smoke, Windows packaged export/sidecar, Android AAR/APK export sullo stesso commit.
- Non risultano prove fisiche di Android/emulatore o Windows GUI. Install/upgrade, lifecycle su device, frame-time p50/p95/p99, CPU/GPU, RAM/VRAM, termiche/batteria e soak restano OPEN.
- L'anomalia Android a bande segnalata in precedenza non è diagnosticata: non attribuire cause senza riproduzione e log.

Il prototipo è reale e avviabile nei target di sviluppo verificati, ma non è una vertical slice integrata né una release candidate.

## 7. Prossimo ordine di lavoro

La sequenza vincolante è in [ROADMAP_TO_COMPLETION.md](ROADMAP_TO_COMPLETION.md); il primo task concreto è in [docs/28_IMPLEMENTATION_BACKLOG.md](docs/28_IMPLEMENTATION_BACKLOG.md). Ordine: (1) UX inventario/storage completa; (2) giornata coerente e feedback/onboarding; (3) generalizzare il dialogo kernel-backed da Luca agli altri NPC; (4) fault injection/recovery SaveStore v2 e persistenza residuale; (5) vertical slice; (6) espansione a regione; (7) profondità dei percorsi di vita; (8) alpha/beta/1.0 regionale.

DEC-046 resta attivo: almeno il 70% dell'effort è rivolto al gioco giocabile fino alla slice. Le sessioni non devono ricadere in espansione reference-only, documentazione ripetitiva o polling della CI. Un'esplicita richiesta del proprietario di rivedere roadmap, scope o architettura rende quel riallineamento il deliverable della sessione; poi si torna all'implementazione.

## 8. Mappa delle fonti

- Visione e baseline proprietario: docs/01_MASTERPLAN_IT.md, docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md.
- Decisioni: docs/06_DECISION_LOG.md; requisiti: docs/05_REQUIREMENTS.md.
- Roadmap e stato: ROADMAP_TO_COMPLETION.md, project-state.json, SESSION_START.md, CONTINUATION.md.
- Regole: AGENTS.md; prompt evergreen: NEW_CHAT_PROMPT.md.
- Specifica slice, backlog, validation: docs/13_VERTICAL_SLICE_SPEC.md, docs/28_IMPLEMENTATION_BACKLOG.md, docs/29_VALIDATION_MATRIX.md.
- Architettura/bridge: docs/07_TECHNICAL_ARCHITECTURE.md, docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md.
- Codice/scene: production/godot; reference kernel e test: prototype/reference_sim.
