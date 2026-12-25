# Roadmap operativa fino alla release 1.0

> **Scopo:** indicare a ogni nuova sessione il prossimo lavoro corretto, nell'ordine delle dipendenze, dalla situazione attuale a una prima release completa e verificabile. Il proprietario ha delegato con DEC-038 le decisioni interne all'agente: questa roadmap guida l'esecuzione senza gate di approvazione aggiuntivi.

## 1. Regola unica di continuità

A ogni sessione:

1. Leggere soltanto `SESSION_START.md`, `AGENTS.md` e `project-state.json` per l'orientamento iniziale.
2. Verificare su GitHub lo stato live di `main`, HEAD, branch, PR, CI e CodeQL; confrontare gli SHA completi.
3. Leggere questa roadmap e partire dal primo gate non completato e non bloccato.
4. Aprire backlog, decisioni, requisiti, specifiche, codice e test soltanto per il task scelto.
5. Completare un'unità di lavoro coerente: implementazione, test, documentazione, revisione, commit e verifica.
6. Aggiornare stato e handoff, lasciando scritto il prossimo task esatto.

**Non ricominciare da zero a ogni chat.** La repository è la memoria durevole; la cronologia della chat è soltanto contesto ausiliario. Non chiedere di nuovo informazioni già registrate. In base a DEC-038 l'agente decide autonomamente le questioni interne al progetto: se una scelta è aperta, confronta le opzioni, sceglie, registra motivazione e conseguenze e procede. Se mancano dispositivi, prove, credenziali o risorse esterne, non inventare risultati: svolgi il lavoro preparatorio possibile e continua con il task indipendente successivo. Non chiedere approvazioni per decisioni interne.

## Protocollo di esecuzione rapida — DEC-051

Una sessione deve iniziare il codice di produzione nella stessa unità di lavoro: una ricognizione in batch, scelta del task non bloccato, implementazione di un incremento giocabile, test minimo pertinente, commit e un solo controllo CI quando disponibile. Vietati polling ripetuti, attese per workflow ancora in coda, letture duplicate e commit di sola documentazione se il codice gameplay può avanzare. Se la prova su un device non è disponibile, registrare il limite e realizzare subito il miglior task indipendente. La documentazione si aggiorna solo quando cambia lo stato. Non dichiarare lavoro in background: ogni sessione consegna ciò che ha realmente implementato.

## 2. Stato di partenza e priorità reale

## Stato operativo corrente — 2026-12-25

Lo screenshot Android fornito dal proprietario mostra il messaggio «Kernel CPython Android collegato.»: è evidenza parziale di avvio/handshake in quella sessione, non identifica SHA o APK e non sostituisce l'acceptance completa. La priorità corrente è migliorare concretamente il gioco visibile; il difetto delle bande orizzontali va riprodotto su device prima di attribuirne la causa. Il vecchio blocco Jetifier è storico: verificare i workflow correnti sul nuovo HEAD solo se rilevante, senza ripetere indagini su run precedenti.

Dopo il packaging, eseguire il checklist \`docs/ANDROID_DEVICE_TEST_CHECKLIST.md\` su emulatore/dispositivo: plugin singleton, inizializzazione CPython, handshake, clock/person/social, SaveStore multi-slot, touch e lifecycle. Non esiste ancora prova fisica. Non distribuire vecchi APK offline come build integrata. Ogni nuova sessione deve riprendere da \`SESSION_START.md\`, \`AGENTS.md\`, \`project-state.json\` e questo stato live; nessuna richiesta di ripetere obiettivo/delega.



- Esistono un design esteso e un reference kernel Python molto testato (566 test); questo non costituisce un videogioco.
- Esiste ora il primo progetto engine di produzione in production/godot/: distretto procedurale, player/controller/camera, porta, NPC placeholder, HUD e salvataggio prototipo. Il bootstrap non equivale ancora a una build o vertical slice verificata.
- Motore: Godot 4.8-stable Standard/GDScript PROVISIONALLY SELECTED under DEC-047; Unreal Engine 5.9 remains the comparative alternative. Windows/Android physical qualification is still OPEN; single-player first; budget €0.
- Il reference kernel ha già coperto numerose regole di simulazione, identità, memoria, persistenza e provenienza. Va mantenuto stabile e riutilizzato: ulteriori feature Python non sono una priorità autonoma.
- I test su filesystem fisici, power-loss, termiche e prestazioni device restano necessari prima della release, ma non bloccano progetto, scena giocabile e sistemi indipendenti.
- Prima milestone: quartiere compatto realmente avviabile, personaggio controllabile, camera, collisioni, interazione con un oggetto, NPC visibile con routine semplice, HUD essenziale e salvataggio/ricaricamento.
- La scelta iniziale del motore può essere **PROVISIONAL** e reversibile, motivata con documentazione ufficiale, licenze e supporto piattaforme. I benchmark fisici successivi possono confermare o cambiare la scelta; non sono prerequisito per iniziare.
- Misurare il progresso in funzionalità visibili e giocabili, non in numero di test, documenti o commit.

## 3. Sequenza dei lavori

Le fasi sono ordinate per dipendenze. Alcune attività preparatorie possono proseguire in parallelo; un gate non può essere dichiarato superato senza le sue prove.

### Fase 0 — Continuità, sicurezza e qualità (permanente)

A ogni modifica:
- rispettare `AGENTS.md`, la politica main-only e il registro delle decisioni;
- usare la delega DEC-038 per decidere autonomamente e registrare ogni scelta tecnica/progettuale; non spendere denaro né introdurre dipendenze a pagamento;
- leggere codice e test prima di cambiare comportamento;
- aggiungere regressioni, proteggere compatibilità dei salvataggi e mantenere documentazione italiana/inglese allineata;
- verificare snapshot freshness e integrità repository per modifiche documentali/configurazione;
- per codice localizzato eseguire compilazione e test mirati; per batch engine eseguire build del target e smoke/acceptance gameplay;
- riservare la suite reference completa e la matrice multipiattaforma ai cambi reference ad alto rischio, ai gate significativi e alla release;
- verificare CI e CodeQL sullo SHA esatto del commit finale, controllando i singoli job;
- lasciare stato e prossimo task aggiornati.

**Uscita continua:** ogni commit è riproducibile, revisionato e accompagnato da prove; nessun esito è inventato.

### Fase 1 — Chiudere in modo sicuro la base della simulazione di riferimento

Questa fase ha due filoni distinti.

#### 1A. Identità dei claim e dipendenza delle prove (decisione autonoma)

Stato attuale: DEC-040/041 hanno implementato in lifesim.claims claim/assertion immutabili, identità canoniche e collegamenti evento tipizzati; DEC-042 ha implementato in lifesim.provenance una proiezione read-only dei metadati di acquisizione per osservazioni, relay, inferenze e contestazioni. DEC-043 ha implementato il classificatore claim-relative dimensionale e fail-closed. I tre incrementi sono VERIFIED dalla matrice completa CI #630 (542 test) e CodeQL #452 sullo SHA esatto `16bd11c3fb7aec704a5505971ddeb8bb41341cc8`. I moduli restano non persistenti e preservano schema v28, eventi e memorie. Non esiste un owner gate: DEC-038 delega le decisioni interne all'agente.

Ordine obbligatorio:
1. DEC-040 ha approvato il dominio workplace-attendance: `present_at_workplace(subject_person_id, workplace_building_id)`, namespace v1 e intervallo UTC half-open. Implementato senza alias o risoluzione fuzzy.
2. Identità canonica del claim, digest SHA-256 versionato e validazione degli ID registrati: IMPLEMENTED e coperti da regressioni.
3. Identità dell'asserzione, polarità separata, source/account esplicito e collegamenti evento-claim tipizzati: IMPLEMENTED e coperti da regressioni. Nessuna identità incidente generica è inferita; nessuna persistenza o migrazione v28.
4. Metadati espliciti di acquisizione e proiezione read-only, detached e deterministica: IMPLEMENTED in lifesim.provenance; missing, stale or dangling facts remain unknown/incomplete.
5. Implementare il classificatore claim-relative a tre esiti — **dependent / independent / unknown** —: IMPLEMENTED in `lifesim.dependencies`, dimensioni separate e limiti fail-closed.
6. Ventidue regressioni mirate aggiunte; la suite aggiornata da 519 a 542 test è VERIFIED da CI #630 e CodeQL #452 sullo SHA esatto. Proseguire con il task di affidabilità contestuale delle fonti, mantenendo separata la calibrazione numerica.

**Divieti:** niente NLP/fuzzy matching, maggioranza, conteggio delle radici come confidenza, adjudication automatica, effetti comportamentali o migrazione dei salvataggi senza una decisione separata e prove dedicate.

Attendibilità contestuale: DEC-045 ha approvato un modello separato, read-only e domain/channel/time-scoped con esiti espliciti, accesso come gate e intervalli Wilson; il runtime read-only è implementato in lifesim.reliability con 24 regressioni ed è VERIFIED da CI #635 e CodeQL #465 sullo SHA esatto `0c27720ae58099f250400fa07a403a51d2bba09b`. Nessun punteggio universale, verità automatica, decay o effetto comportamentale è autorizzato.

#### 1B. Durabilità e portabilità dei salvataggi

**Non-blocking rule DEC-046:** filesystem fisici, power-loss e decisione sui filesystem di rete sono gate di qualifica pre-release, non prerequisiti per scelta provvisoria del motore, bootstrap engine, controller, NPC o vertical slice. Se mancano dispositivi, mantenerli OPEN e proseguire con gameplay indipendente.

Stato attuale: SaveStore ha test per checksum, backup, sostituzione atomica, fsync POSIX, lock multiprocesso, journal autosave, interruzione di processo ed ENOSPC simulato. Il nuovo harness non distruttivo è implementato e verificato end-to-end su volumi temporanei CI Ubuntu/Windows (43 test Ubuntu; 42 + 1 skip intenzionale Windows) in CI #630. Queste prove **non** dimostrano sicurezza contro perdita fisica di alimentazione né qualificano i filesystem reali dei dispositivi target.

Ordine:
1. Mantenere una matrice esplicita di garanzie e limiti per POSIX, Windows, Android app-private storage e filesystem di rete.
2. Consolidare test deterministici per ogni punto di interruzione del journal, writer concorrenti, file corrotti/mancanti, recovery idempotente, ENOSPC e compatibilità delle versioni.
3. **COMPLETATO:** harness ripetibile `scripts/save_store_qualification.py`, report JSON minimizzato, directory temporanea sul volume selezionato, rilevamento fail-closed delle due regressioni di crash e smoke execution in CI su Ubuntu/Windows.
4. Qualificare su filesystem locali Windows e Android reali, quando i dispositivi/ambienti sono disponibili; eseguire test di interruzione/alimentazione soltanto su dati sacrificabili e con protocollo controllato.
5. Decidere esplicitamente se i filesystem di rete siano fuori supporto oppure implementare e testare semantiche specifiche.
6. Integrare UI per slot, backup, recovery e messaggi d'errore nel progetto engine, non nel kernel autorevole.

**Gate:** non dichiarare supporto o power-loss safety per una piattaforma/filesystem senza test reali riproducibili. Se un device non è disponibile, lasciare il gate aperto e avanzare con harness e test automatici.

### Fase 2 — Scelta pragmatica del motore e bootstrap produzione

Questa fase deve essere breve e non può trasformarsi in un altro progetto di benchmark senza gioco.

1. **COMPLETATO PROVISIONALMENTE (DEC-047):** Godot 4.8-stable Standard/GDScript selezionato sotto DEC-038 usando release, piattaforme, licenza e costo ufficiali. Unreal Engine 5.9 resta l'alternativa per confronto.
2. Fissare editor/runtime, SDK/NDK/toolchain e convenzioni; non attendere benchmark fisici per creare il progetto.
3. **IMPLEMENTATO E VERIFICATO:** progetto reale in production/godot/, distretto procedurale, player/controller/camera, porta e oggetti domestici interagibili, NPC waypoint, HUD/pausa e prototipo save/load; headless gameplay smoke superato su Linux e Windows.
4. Eseguire import headless e gameplay/save-load smoke via .github/workflows/godot-game-smoke.yml; correggere gli errori prima di estendere.
5. **COMPLETATO PER WINDOWS DEBUG:** preset x86_64 e workflow riproducibile; export, avvio headless e upload artifact verificati sullo SHA `6fd953e`. Manual GUI play, firma e installazione utente restano aperti. Predisporre/exportare Android e distinguere build host da test su device fisico.
6. Integrare SimulationBridge/SimulationPersistence; sostituire la routine NPC e il salvataggio locale provvisori senza duplicare regole kernel.
7. Confrontare Godot e Unreal con workload equivalente su build pacchettizzate; lasciare esplicitamente UNMEASURED i gate device non eseguiti.

**Gate parziale:** scelta provvisoria, progetto engine reale, import/gameplay smoke Linux+Windows e Windows debug export/avvio headless sono VERIFIED. Il sidecar loopback token-authenticated e il client Godot StreamPeerTCP hanno superato lo smoke end-to-end su Linux e Windows (handshake, clock, nearby, SaveStore e idempotenza). CI avvia il sidecar esternamente; runtime Python bundling e process lifecycle in-game, Android/device restano OPEN.

### Fase 3 — Primo gameplay giocabile (priorità massima)

Implementare più componenti compatibili in batch coerenti:

- Game mode/bootstrap, pawn/player character, input mapping e movimento terza persona.
- Camera orbit/shoulder, collisioni, gravità, salto e gestione input tastiera/controller/touch secondo target.
- Piccolo ambiente esterno con collisioni, strada/marciapiede e un edificio accessibile o una stanza.
- **IMPLEMENTATO:** sistema di interazione contestuale riutilizzabile per porta, divano, piano cucina e letto; estendere a servizi, negozi e oggetti con effetti kernel-backed.
- HUD essenziale, feedback di interazione e menu pausa.
- Un NPC visibile con locomozione/nav, identità, routine giornaliera minima e interazione semplice.
- Collegamento al SimulationBridge soltanto per i comandi e read model già disponibili; non duplicare le regole del kernel.
- Salvataggio e caricamento del minimo stato giocabile, con test di round-trip.

**Gate:** da un checkout pulito si può avviare il gioco, controllare il personaggio, esplorare la scena, interagire con almeno un oggetto e un NPC, salvare, riavviare e ricaricare. Una demo Python o una scena statica non supera il gate.

### Fase 4 — Vertical slice integrata

Seguire docs/13_VERTICAL_SLICE_SPEC.md, ampliando il primo distretto già giocabile anziché ricostruirlo:

- Esterni e interni coerenti, accessi e oggetti interagibili.
- Piccolo cast di NPC persistenti con bisogni, routine, attività, memoria e conseguenze non onniscienti.
- Un ciclo di lavoro/retribuzione e interazioni sociali con relazioni persistenti.
- Tempo, giorno/notte, meteo e un mezzo/servizio di trasporto essenziale.
- Inventario, economia di base, UI leggibile, animazioni/audio essenziali.
- Salvataggio multi-slot, chiusura, riavvio e caricamento con recovery.
- Build Windows e Android; profili di qualità distinti e profiling sui dispositivi reali disponibili.

**Gate:** un giocatore può completare un ciclo di vita breve senza strumenti di sviluppo; i sistemi sono integrati, i dati persistono e i limiti di prestazione sono misurati dove esiste hardware.

### Fase 5 — Espansione dei sistemi e della scala

Solo dopo la vertical slice:
1. ampliare sistemi economici, professioni, famiglie, relazioni, servizi, trasporti, proprietà e attività quotidiane secondo requisiti approvati;
2. implementare streaming regionale, LOD di simulazione, gestione della popolazione e salvataggi incrementali;
3. costruire strumenti per authoring, validazione, localizzazione e provenienza degli asset;
4. generare nuovi quartieri e contenuti con test di coerenza, accessibilità e performance;
5. stress-testare simultaneamente popolazione, eventi, economia, memoria, traffico e persistenza;
6. controllare che ogni nuova feature sia integrata nel gameplay, non soltanto presente nel modello dati.

**Gate:** ogni sistema rilasciato ha requisiti tracciabili, test, performance note e integrazione giocabile; la crescita del mondo non rompe i budget della slice.

### Fase 6 — Qualificazione finale e release 1.0

1. Chiudere la matrice requisiti: ogni requisito deve essere VERIFIED oppure esplicitamente DEFERRED/REJECTED con decisione del proprietario.
2. Produrre build Windows e Android distribuibili secondo le regole di piattaforma applicabili; verificare installazione, aggiornamento, avvio, sospensione/ripresa e disinstallazione.
3. Eseguire regressione completa, test di migrazione salvataggi, recovery, soak test, crash triage, sicurezza, accessibilità e localizzazione.
4. Ripetere benchmark fisici e termici sulle configurazioni di riferimento approvate e pubblicare i report.
5. Verificare licenze e provenienza di ogni asset, font, audio, plugin e dipendenza; nessun elemento senza approvazione/licenza verificabile.
6. Preparare note di rilascio, istruzioni utente, supporto ai salvataggi, rollback e piano per hotfix.
7. Presentare la release candidate al proprietario e ottenere approvazione esplicita alla pubblicazione.

**Definizione di completamento:** la release 1.0 è pronta quando le build giocabili Windows e Android soddisfano la vertical slice e lo scope definito autonomamente sotto DEC-038, la matrice di validazione è chiusa, la persistenza e le prestazioni sono qualificate su hardware reale e tutte le evidenze sono pubblicate. Non serve un'ulteriore approvazione interna del proprietario. La pubblicazione su store o l'accettazione di termini legali resta un'azione dell'intestatario dell'account, non una decisione tecnica dell'agente.

## 4. Come scegliere il prossimo task

Per ogni nuova sessione scegliere il primo task disponibile secondo questa regola:

1. Attività di produzione che rende il gioco avviabile o più giocabile; non aprire un nuovo filone reference-only se non blocca un requisito del gioco.
2. Se richiede hardware, credenziali, dati o prove non disponibili, registrare il limite e scegliere il successivo task indipendente; non chiedere approvazioni per decisioni interne.
3. Preferire attività con risultato end-to-end, criteri di accettazione chiari e test eseguibili.
4. Non produrre commit cosmetici, non rifare test/documentazione già validi e non aprire attività di fase successiva che dipendono da un gate non superato.
5. Se rimane soltanto una dipendenza esterna o una prova fisica non disponibile, registrarla e continuare il lavoro engine/gameplay indipendente; non sostituire il gameplay con altri harness o documenti.

## 5. Definizione universale di task completato

Un task passa a VERIFIED soltanto quando:
- codice/contenuto è presente e coerente con requisiti e decision log;
- test di regressione/accettazione coprono casi positivi, negativi e limiti;
- snapshot e integrità repository passano;
- la verifica è proporzionata al rischio e comprende un controllo eseguibile della funzionalità modificata; la matrice completa è riservata ai gate reference ad alto rischio e alla release;
- documentazione, backlog, matrice e report sono aggiornati;
- diff revisionato, nessun artefatto o segreto non necessario;
- commit su main e CI + CodeQL completati sullo SHA esatto;
- limitazioni residue e prossimo task sono registrati.

## 6. Fonti da seguire

- Regole e autorizzazioni: `AGENTS.md`.
- Stato ed evidenze correnti: `project-state.json` e `SESSION_START.md`.
- Decisioni approvate: `docs/06_DECISION_LOG.md`.
- Requisiti: `docs/05_REQUIREMENTS.md` e `docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md`.
- Dettaglio delle attività: `docs/28_IMPLEMENTATION_BACKLOG.md` e `docs/29_VALIDATION_MATRIX.md`.
- Specifiche e contratti: aprire il documento numerato pertinente alla fase.
- Codice e test: sono la prova dell'implementazione reale; un documento di design non prova che una feature esista.
- Handoff storico: `CONTINUATION_HISTORY.md`, da non usare come stato operativo.


### Checkpoint produzione — 2026-12-24

DEC-048: native CPython 3.13.18 arm64 build/package gate passed (workflow #3, artifact `17794011132`, 80,461,617 bytes). ELF64/AArch64 libpython, headers, stdlib, fcntl/_hashlib/_ssl/zlib and checksums independently verified. Next gate: Android GDExtension C++ + plugin v2 Gradle/AAR; no in-game interpreter yet.

DEC-048 seleziona l'host Android CPython embedded. Primo gate in corso: cross-build CPython 3.13.18 arm64 con driver ufficiale, NDK 27.3.13750724/API 21, verifica moduli e staging JNI/stdlib. Nessun runtime in Godot ancora; APK Android resta offline.

Godot workflow #41, fast targeted #94 e CodeQL #527 SUCCESS sullo SHA `c0146f62128b231857420032e9782e2ce4bc287d`. Windows x86_64 artifact `17792648082` (48,002,450 byte), CPython 3.14.11 e lifecycle sidecar stop/restart/clock health/stop verificato; Android arm64 APK `17793640505` (54,796,787 byte) esportato, firmato e verificato. Mobile touch responsive e NPC 3D name/activity kernel-backed verificati. Android resta offline fino al runtime CPython embedded DEC-048; nessun device smoke dichiarato.

Godot workflow #40, fast targeted #93 e CodeQL #526 **SUCCESS** sullo SHA `c8176e9d1f5f22ac47c41440b6d20f1291bde464`. Windows x86_64 artifact `17792267914` (48,001,160 byte), CPython 3.14.11, lifecycle sidecar stop/restart/clock health/stop verificato; Android arm64 APK `17793266327` (54,794,326 byte) esportato, firmato e verificato. Mobile sprint, HUD responsive e rilascio input al focus-loss verificati in smoke. Android resta offline fino all'host kernel; nessun device smoke dichiarato.

Godot workflow #37, fast targeted #89 e CodeQL #522 **SUCCESS** sullo SHA `c74c2afe73ab77cd94d33c230e95a1572c5b429f`. Windows x86_64 artifact `17787650207` (47,999,531 byte), CPython 3.14.11, lifecycle sidecar stop/restart/clock health/stop verificato; Android arm64 APK `17787296306` (54,791,504 byte) esportato, firmato e verificato. HUD NPC kernel-backed verificato. Android resta offline fino all'host kernel; nessun device smoke dichiarato.

Godot workflow #33, fast targeted #84 e CodeQL #517 **SUCCESS** sullo SHA `e3c4f27ba4d43c9d05837b371b4aa22f6a89562f`. Windows x86_64 artifact `17786547953` (47,997,690 byte) con CPython 3.14.11 e sidecar lifecycle verificato; Android arm64 debug APK `17785653154` (54,786,561 byte) esportato, allineato, firmato e verificato per package/version/architettura. Android resta offline fino all'host kernel; nessun device smoke dichiarato.

Nuovo batch: le interazioni con Luca inviano comandi sociali `greet`, `small_talk`, `compliment` al kernel tramite SimulationBridge; la smoke verifica ricevuta e bisogno sociale. La verifica CI sul nuovo SHA è pendente.

DEC-047 ha selezionato provvisoriamente Godot 4.8. Il progetto `production/godot/` include distretto, player/camera/collisioni, porta, NPC waypoint, HUD, pausa, salvataggio locale e oggetti domestici interattivi (divano, cucina, letto). Workflow #12 sullo SHA `9733c46f1e31bf22674be999f2b59bb28d304d62`: smoke gameplay e SimulationBridge end-to-end Linux/Windows, export Windows Desktop x86_64, avvio headless dell'eseguibile e upload artifact sono tutti passati. Il client GDScript StreamPeerTCP verifica handshake, clock, nearby, SaveStore round-trip e idempotenza comandi contro il sidecar Python. Artifact ZIP 34,847,797 byte, ID `17765514888`, scade 2027-01-07. Fast targeted #61 e CodeQL #494 sono verdi sullo stesso SHA. Il gioco non bundle/avvia ancora Python; restano aperti process lifecycle, NPC kernel-backed, manual GUI, Android/device e vertical slice completa.
