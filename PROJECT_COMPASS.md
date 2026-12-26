# LIFE SIMULATION WORLD — Project Compass

> Documento operativo unico per capire il prodotto, distinguere la visione finale dallo stato del prototipo e trovare le fonti corrette senza rileggere l'intera repository. In caso di conflitto: decision log e requisiti approvati definiscono le scelte; codice e test definiscono ciò che esiste; questo documento e `project-state.json` riassumono lo stato.

## 1. Identità del progetto

**LIFE SIMULATION WORLD** è un simulatore di vita open world 3D, contemporaneo, realistico e single-player. Il giocatore deve poter scegliere liberamente che vita costruire, cambiare obiettivi, esplorare, lavorare, studiare, creare relazioni, abitare, viaggiare, gestire denaro e proprietà, fondare attività e affrontare le conseguenze delle proprie azioni.

Non è un gioco con una campagna criminale o una missione principale obbligatoria. Il mondo e i suoi abitanti devono continuare a funzionare autonomamente. La promessa centrale è una simulazione coerente e causale che genera opportunità e conseguenze dalle interazioni tra persone, luoghi, economia, ambiente e tempo.

Il riferimento generale è la libertà di un sandbox open world come GTA, ma con la vita quotidiana e la società — non la trama criminale — al centro.

## 2. Visione finale approvata

La direzione deriva dal masterplan e dalle risposte Q01–Q40 accettate, con le precisazioni registrate per Q15, Q16, Q18, Q29 e Q34.

- **Mondo:** molto grande, ispirato alla Terra, con città, periferie, paesi, campagne, coste, montagne, aree industriali e ambienti naturali. Esperienza di esplorazione continua tramite streaming e persistenza.
- **Libertà:** nessun obiettivo universale imposto. Le azioni contestuali non devono essere limitate a missioni pre-scritte; il mondo ne valuta fattibilità, permessi, rischi e conseguenze.
- **Personaggio:** protagonista ampiamente personalizzabile, più visuali e progressione basata su pratica, apprendimento ed esperienza.
- **NPC:** identità persistenti, bisogni, obiettivi, personalità, occupazioni, orari, relazioni, memoria selettiva e conoscenza non onnisciente. Livelli di dettaglio in base a distanza e importanza, senza perdita di continuità.
- **Relazioni e famiglia:** legami numerosi, sovrapposti, diretti e asimmetrici; famiglia e household non sono la stessa cosa. Inclusi percorsi solitari, famiglie diverse, cura, amicizia, rivalità, relazioni professionali e sentimentali.
- **Vita e lavoro:** bisogni, salute, istruzione, abilità, professioni, carriere, impiego, lavoro autonomo, imprese, denaro, debiti, acquisti, inventario, proprietà, abitazioni, servizi e attività quotidiane.
- **Mondo reattivo:** giorno/notte, meteo, stagioni, mobilità, trasporto pubblico, veicoli, economia locale, regole di accesso, reputazione contestuale e conseguenze sociali/economiche/legali.
- **Tono:** adulto e non moralistico. Le interazioni sessuali esplicite restano limitate a personaggi adulti e consensuali; il consenso è specifico, attuale e revocabile.
- **Presentazione:** 3D dettagliato, animazioni contestuali, audio ambientale, interfacce accessibili e selezionabili. La qualità deve scalare tra piattaforme senza alterare arbitrariamente la simulazione.
- **Piattaforme:** Windows e Android in priorità; offline e single-player come base. Touch, mouse/tastiera e controller dove supportati.
- **Costo:** obiettivo 0 €. Niente dipendenze, asset, servizi o abbonamenti a pagamento senza autorizzazione esplicita.

“Possibilità quasi infinite” significa combinazioni emergenti di sistemi finiti, dati modulari, NPC autonomi, contenuti procedurali controllati e conseguenze persistenti; non una promessa letteralmente infinita.

## 3. Tre livelli da non confondere

| Livello | Significato | Cosa NON significa |
|---|---|---|
| **Visione finale** | Il simulatore open world ampio e profondamente sistemico descritto sopra. | Non è il contenuto già presente nel repository. |
| **Vertical slice** | Una prova integrata e densa in un quartiere compatto: un giorno giocabile, NPC, interazioni, lavoro, economia, relazioni, ambiente e salvataggi. | Non è il gioco finale né un'autorizzazione a ridurre la visione a un singolo quartiere. |
| **Release 1.0** | Prima versione completa, stabile e distribuibile che realizza una parte sostanziale e coerente della promessa: mondo realmente esplorabile, vita quotidiana, società persistente, sistemi centrali integrati, contenuti e qualità sufficienti, Windows e Android qualificati. | Non deve includere necessariamente ogni regione del pianeta o centinaia di professioni simulate tutte in profondità; le esclusioni devono essere deliberate e documentate, non introdotte per inerzia. |

**Regola di protezione dello scope:** le esclusioni della vertical slice sono temporanee. Non diventano automaticamente esclusioni dalla release 1.0. Nessuna feature approvata viene rimossa solo perché non è ancora implementata. L'esatto catalogo di contenuti della 1.0 va definito attraverso backlog e criteri di accettazione, mantenendo intatti i pilastri della visione.

## 4. Architettura e responsabilità

- **Produzione 3D:** `production/godot/` — Godot 4.8 Standard/GDScript, rendering, input, camera, collisioni, animazioni, audio, HUD, scene, presentazione e interazione.
- **Simulazione autorevole:** `prototype/reference_sim/src/lifesim/` — kernel Python di riferimento per identità, clock, regole di dominio, entità, eventi causali, economia, NPC, relazioni, viaggi e persistenza. È un prototipo engine-independent e una fonte di regole/test, non il gioco 3D.
- **Confine host:** `docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md`, `production/godot/scripts/simulation_bridge_client.gd` e `production/godot/tools/simulation_host.py`. Il motore invia comandi validati e legge proiezioni detached; non deve duplicare regole del kernel.
- **Persistenza di simulazione:** `SimulationPersistence` + `SaveStore` possiedono snapshot, migrazioni, slot, checksum, backup e recovery. I dati puramente visuali possono restare host-side; denaro, identità, inventario, relazioni e outcome devono diventare kernel-authoritative.
- **Contenuti:** `content/manifest.json` registra provenienza e licenza. Il catalogo è intenzionalmente vuoto finché gli asset non sono realmente creati/importati e revisionati.
- **Android:** CPython 3.13 arm64 embedded tramite Godot Android plugin v2 Kotlin/JNI e Gradle/AAR; desktop Windows usa CPython 3.14.11 embeddable e il sidecar loopback. Packaging, startup del runtime, handshake e acceptance su device sono gate distinti.

**Vincolo architetturale fondamentale:** esiste un solo mondo autorevole. Gli attori Godot rappresentano entità con ID stabili; non sono l'identità delle entità. Il player deve essere una vera Person del kernel, non un secondo insieme di bisogni/denaro/lavoro gestito localmente.

## 5. Decisioni tecniche attuali

- Godot 4.8-stable Standard/GDScript è selezionato **provvisoriamente** con DEC-047 per il bootstrap e lo sviluppo della prima build reale. Non è una decisione finale fondata su benchmark comparativi.
- Unreal Engine 5.9 resta alternativa da confrontare solo con workload equivalente, build pacchettizzate e misure reali.
- Renderer Godot Mobile è una base di portabilità, non prova di fedeltà visiva o prestazioni.
- Windows e Android sono target primari; multiplayer è differito.
- Prestazioni 1080p/60 fps sono un obiettivo da misurare su hardware nominato, non una garanzia. POCO F7 è il primo riferimento Android; PC Windows di riferimento ancora da definire.
- Decisioni interne delegate con DEC-038: non chiedere approvazioni per scelte tecniche/creative interne. Registrare motivazione, alternative, rischi, reversibilità e prove nel decision log.

## 6. Stato reale del prodotto — 2026-12-25

**Gioco Godot:** esiste un prototipo 3D con distretto procedurale, strada/piazza/parco, casa con interno, protagonista umanoide procedurale, camera third-person, movimento, collisioni, animazioni base, interazioni domestiche, bacheca lavoro, HUD mobile, touch, clock/day-night e NPC Luca con schedule/route projection kernel-backed.

**Kernel di riferimento:** 584 funzioni di test nel sorgente (519 kernel/bridge/domain, 43 SaveStore, 22 scenari). Full matrix CI #642 ha superato 576 test su tutti i 10 job Python 3.11–3.15 × Ubuntu/Windows sullo SHA `25a7ee99b3c02c8f0332252ba21a69410cf21cc9`; otto nuove regressioni player/shop/employment attendono una matrice aggiornata. CodeQL #613 ha completato le analisi Python/Actions sullo SHA `d582c088e78f18bb2064ea9f601e74adc4900003`; la baseline CodeQL abbinata alla full matrix resta #602 sullo SHA #642. Fast #180 e matrix #645 si sono fermate al preflight per snapshot obsoleto; il conteggio è stato riallineato.

**Stato CI più recente:** CodeQL #614 è passato sullo SHA `4474c1e276a39567add37115c86901b520ee547a`. Fast #180/#181 si sono fermate per snapshot/integrity prima di completare la validazione; l'inventario è ora 584. Godot #112 è riuscito sullo SHA `b9a3f00d78a6b06f643b548d1085f95887736b80`: smoke Linux/Windows, Windows packaged export/sidecar lifecycle e Android arm64 APK export sono passati. L'API14 employment/WorkTask e la UI Godot sono più recenti e attendono exact-SHA smoke; APK export non equivale a device acceptance.

**Player parzialmente integrato:** il sidecar crea una Persona kernel distinta `player-protagonist`, persistente con backfill dei vecchi slot. `register_presence` sincronizza coarse location; `adjust_needs` applica atomicamente delta validati e aggiorna `Person.energy`; il PlayerStatus HUD legge `read_person`. Sleep/shower/relax sono kernel-authoritative. Il catalogo Market via `read_shop_catalog`, l'acquisto groceries via `purchase_product` e il consumo via `consume_product` sono integrati nel pannello Godot; acceptance esatta pending. Job/WorkTask/payroll, inventory/storage più ampi, relazioni complete e transform/appearance restano da integrare.

**Android:** il precedente workflow CPython #29 e un precedente APK export sono passati su SHA `697df2c`, ma sul più recente SHA `81cb0ad` il CPython build #30 è fallito per HTTP 429 da Maven Central, e il job APK #75 ha fallito aspettando l'AAR. Uno screenshot precedente mostrava il messaggio di connessione CPython Android: evidenza parziale di una sessione, senza provenienza SHA/full acceptance. Non dimostra round-trip completo, lifecycle o prestazioni su device. Le bande orizzontali frammentate non hanno ancora una causa verificata.

**Non esiste ancora** una vertical slice integrata e accettata, una release Windows/Android qualificata, una misura di prestazioni/termiche su device, una verifica manuale GUI Windows, né un acceptance Android completo.

## 7. Prossimo ordine di lavoro

1. Risolvere la mancata risoluzione Gradle di `org.jetbrains.kotlin.android:2.1.21` nell'export Godot Android, confrontando il progetto Gradle generato con il build plugin `android/godot-plugin` che ha prodotto correttamente l'AAR. Evitare workaround non riproducibili o dipendenze a pagamento.
2. Ottenere gameplay smoke Godot headless Linux/Windows e Windows export sullo stesso SHA, evitando cancellazioni da concurrency; ripetere poi l'APK export.
3. Integrare il player come entità kernel con ID stabile, bisogni, wallet/ledger, lavoro e save/load autorevoli. Rimuovere la duplicazione host-side senza rompere vecchi salvataggi.
3. Verificare e ampliare il flusso Market end-to-end (fondi insufficienti, stock, peso, retry, consumo, bisogni, saldo, inventario e save/load), poi collegare il lavoro a Job/WorkTask.
4. Collegare relazioni e interazioni sociali persistenti del protagonista, riusando i comandi e i read model esistenti.
5. Trasformare i sistemi in una giornata di gioco coerente; espandere cast, interni, attività, job/task e servizi.
6. Completare il test Android integrato (runtime init, handshake, clock, person, social, SaveStore, touch, pause/resume, process restart) su emulatore/device; diagnosticare le bande solo con build, logcat e device/renderer identificati.
7. Elevare qualità di contenuti, animazioni, audio, UI, accessibilità, streaming e simulation LOD; qualificare prestazioni Windows/Android.
8. Definire e chiudere per gradi il perimetro di contenuti della release 1.0, senza confondere la vertical slice con la visione completa.

## 8. Mappa rapida della repository

| Domanda | Fonte da aprire |
|---|---|
| Qual è la visione e cosa non va ridotto? | Questo file; poi `docs/01_MASTERPLAN_IT.md` e `docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md`. |
| Da dove riprendere nella nuova chat? | `SESSION_START.md`, `AGENTS.md`, `project-state.json`, `CONTINUATION.md`. |
| Quali scelte sono state deliberate? | `docs/06_DECISION_LOG.md`. |
| Quali requisiti ha confermato il proprietario? | `docs/05_REQUIREMENTS.md`, `docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md`. |
| Qual è la sequenza fino a 1.0? | `ROADMAP_TO_COMPLETION.md`; attività atomiche in `docs/28_IMPLEMENTATION_BACKLOG.md`. |
| Come si prova la slice? | `docs/13_VERTICAL_SLICE_SPEC.md` e `docs/29_VALIDATION_MATRIX.md`. |
| Come funziona il bridge? | `docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md` e il codice host/client. |
| Che cosa è davvero implementato nel kernel? | `prototype/reference_sim/README.md`, codice e `docs/36_REFERENCE_PROTOTYPE_TEST_REPORT.md`. |
| Come si lancia/verifica Godot? | `production/godot/README.md` e `.github/workflows/godot-game-smoke.yml`. |
| Quali sono le prove Android? | `docs/ANDROID_DEVICE_TEST_CHECKLIST.md`, `.github/workflows/android-python-runtime.yml`, workflow Godot; distinguere AAR, APK e device. |
| Quali documenti esistono? | Indice completo in `README.md`; i 76 documenti numerati non vanno letti tutti a ogni sessione. |

## 9. Regola di verità

Un design document prova che una funzione è stata progettata, non implementata. Un test Python prova la regola del kernel, non la UI 3D. Un export APK prova la confezione, non il runtime sul telefono. Una build desktop non prova prestazioni Android. Un commit non prova una feature finché il controllo pertinente non passa. In ogni handoff riportare sempre SHA, job, test eseguiti e limiti residui.
