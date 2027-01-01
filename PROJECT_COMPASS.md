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

## 6. Stato reale — evidenze verificate al 1 gennaio 2027

### Produzione Godot

Esiste un prototipo 3D con distretto/casa e interno, player umanoide, third-person controller/camera/collisioni, controlli tastiera e touch, HUD, clock/day-night e roster NPC Luca/Ada/Marta con identità, schedule, route e stato kernel-backed. Il protagonista è una Person persistente del kernel con presence, bisogni, wallet/ledger, Market, WorkTask/payroll, inventario multi-contenitore e pasti da dispensa. API19 mantiene attività e durata nel kernel; la HUD legge il planner e mostra sia spiegazioni dei prerequisiti sia lo spunto giornaliero facoltativo. Il dialogo target-ID-parametrico funziona per i tre residenti; il riepilogo eventi mostra soltanto interazioni social.interaction_resolved in presenza con provenienza participant_event e partecipazione sia del protagonista sia del residente selezionato. Lo storage mostra peso/capacità residua, accesso localizzato e motivazioni di rifiuto kernel tradotte in istruzioni italiane.

Sul commit corrente `b810f87ac8e50b16da908ce3f3741c1ee4d0206c`, Godot #213 ha superato Linux headless gameplay/SimulationBridge/save-load smoke, Windows x86-64 development export e Android arm64 debug APK. Android CPython AAR #170, Fast #378 e CodeQL #812 sono PASS sullo stesso SHA. Il nuovo smoke include il controllo dei limiti del selettore quantità; la regressione host del retry dopo save/restore è inclusa nella matrice reference #733 sullo SHA precedente `099a741dbd82c8de94545ac4973b7ccf82fc2c64`. La baseline congiunta completa CI #724 + CodeQL #793 (593 test/10 job) resta PASS sullo stesso SHA `b7fafbc6660c3156a17c25177a3ea82a082479c3`; #733 è una matrice reference più recente ma priva di CodeQL completato sullo stesso SHA. La guida giornaliera era già stata verificata attraverso la matrice Linux/Windows/Android da Godot #206 + AAR #163 sullo SHA `14bb838e4116eb45da1882374ebba47c8a665326`.

### Evidenza CI e limiti

- Checkpoint live 1 gennaio 2027: `main` HEAD `b810f87ac8e50b16da908ce3f3741c1ee4d0206c`, unico branch `main`, zero PR e issue aperte.
- Fast #378, CodeQL #812 e Android CPython AAR #170: PASS sullo SHA corrente `b810f87ac8e50b16da908ce3f3741c1ee4d0206c`.
- Godot #213: Linux headless smoke, Windows x86_64 development export e Android arm64 debug APK PASS sullo stesso SHA.
- Baseline congiunta full CI #724 + CodeQL #793: 593 test/10 job PASS sullo stesso SHA `b7fafbc6660c3156a17c25177a3ea82a082479c3`.
- Matrice reference più recente #733: 593 test/10 job PASS sullo SHA `099a741dbd82c8de94545ac4973b7ccf82fc2c64`; CodeQL #811 sul medesimo SHA è stato cancellato, quindi non sostituisce la coppia abbinata #724/#793.
- Godot #206 + CPython AAR #163: Linux headless, Windows export e Android arm64 APK PASS sullo stesso SHA `14bb838e4116eb45da1882374ebba47c8a665326`, per la guida giornaliera.
- Le build/export non dimostrano acceptance fisica Android o GUI Windows, install/upgrade, prestazioni sostenute, frame-time p50/p95/p99, memoria, termiche, batteria o crash recovery da interruzione reale.
- L'anomalia Android a bande resta non diagnosticata: non attribuire cause senza riproduzione, SHA APK, device/GPU/OS e log.

Il prototipo è reale e avviabile nei target di sviluppo verificati, ma non è una vertical slice integrata né una release candidate.

## 7. Prossimo ordine di lavoro

La sequenza vincolante è in [ROADMAP_TO_COMPLETION.md](ROADMAP_TO_COMPLETION.md); il primo task concreto è in [docs/28_IMPLEMENTATION_BACKLOG.md](docs/28_IMPLEMENTATION_BACKLOG.md). Ordine: (1) completare il ciclo storage residuo (categorie/unità, quantità, round-trip e idempotenza); (2) giornata coerente e feedback/onboarding; (3) approfondire dialogo multi-residente e branching, mantenendo la semantica nel kernel; (4) fault injection/recovery SaveStore v2 e persistenza residuale; (5) vertical slice; (6) espansione a regione; (7) profondità dei percorsi di vita; (8) alpha/beta/1.0 regionale.

DEC-046 resta attivo: almeno il 70% dell'effort è rivolto al gioco giocabile fino alla slice. Le sessioni non devono ricadere in espansione reference-only, documentazione ripetitiva o polling della CI. Un'esplicita richiesta del proprietario di rivedere roadmap, scope o architettura rende quel riallineamento il deliverable della sessione; poi si torna all'implementazione.

## 8. Mappa delle fonti

- Visione e baseline proprietario: docs/01_MASTERPLAN_IT.md, docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md.
- Decisioni: docs/06_DECISION_LOG.md; requisiti: docs/05_REQUIREMENTS.md.
- Roadmap e stato: ROADMAP_TO_COMPLETION.md, project-state.json, SESSION_START.md, CONTINUATION.md.
- Regole: AGENTS.md; prompt evergreen: NEW_CHAT_PROMPT.md.
- Specifica slice, backlog, validation: docs/13_VERTICAL_SLICE_SPEC.md, docs/28_IMPLEMENTATION_BACKLOG.md, docs/29_VALIDATION_MATRIX.md.
- Architettura/bridge: docs/07_TECHNICAL_ARCHITECTURE.md, docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md.
- Codice/scene: production/godot; reference kernel e test: prototype/reference_sim.
