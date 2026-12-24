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

## 2. Stato di partenza

- Esiste una base di progettazione estesa e un prototipo Python indipendente dal motore.
- Il prototipo di riferimento contiene 541 test sorgente: 477 kernel/bridge/domain, 42 SaveStore e 22 scenari. La baseline esatta precedente è CI #623 e CodeQL #432 sullo SHA `ab121f3c608c0eecfcb267cfacd81ddd7eb3a278` con 519 test; i 21 test DEC-043 sono in attesa della nuova matrice. È una prova di logica, non il gioco 3D.
- La CI di riferimento copre CPython 3.11–3.15 su Ubuntu e Windows; CodeQL analizza Python e GitHub Actions. Le prove registrate in `project-state.json` sono baseline: ogni sessione deve verificare lo SHA live.
- Il motore resta **OPEN**. Unreal Engine 5.9 è **PROPOSED**, non scelto né approvato.
- Le piattaforme prioritarie sono Windows e Android; single-player first; budget obiettivo €0.
- Non esistono ancora progetto engine di produzione, mondo 3D giocabile, controller, build distribuibili o vertical slice integrata.
- Il contratto d'identità dei claim NPC workplace-attendance del documento 76 è **APPROVED/IMPLEMENTED** come modello immutabile e validato; non persiste ancora asserzioni e non modifica schema v28 o comportamento NPC. La proiezione read-only dei metadati di acquisizione è implementata sotto DEC-042; il classificatore claim-relative del documento 75 resta **PROPOSED**.

## 3. Sequenza dei lavori

Le fasi sono ordinate per dipendenze. Alcune attività preparatorie possono proseguire in parallelo; un gate non può essere dichiarato superato senza le sue prove.

### Fase 0 — Continuità, sicurezza e qualità (permanente)

A ogni modifica:
- rispettare `AGENTS.md`, la politica main-only e il registro delle decisioni;
- usare la delega DEC-038 per decidere autonomamente e registrare ogni scelta tecnica/progettuale; non spendere denaro né introdurre dipendenze a pagamento;
- leggere codice e test prima di cambiare comportamento;
- aggiungere regressioni, proteggere compatibilità dei salvataggi e mantenere documentazione italiana/inglese allineata;
- eseguire snapshot check, integrità repository, suite completa e smoke test;
- verificare CI e CodeQL sullo SHA esatto del commit finale;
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

Stato attuale: SaveStore ha test per checksum, backup, sostituzione atomica, fsync POSIX, lock multiprocesso, journal autosave, interruzione di processo ed ENOSPC simulato. Il nuovo harness non distruttivo è implementato e verificato end-to-end su volumi temporanei CI Ubuntu/Windows (43 test Ubuntu; 42 + 1 skip intenzionale Windows) in CI #630. Queste prove **non** dimostrano sicurezza contro perdita fisica di alimentazione né qualificano i filesystem reali dei dispositivi target.

Ordine:
1. Mantenere una matrice esplicita di garanzie e limiti per POSIX, Windows, Android app-private storage e filesystem di rete.
2. Consolidare test deterministici per ogni punto di interruzione del journal, writer concorrenti, file corrotti/mancanti, recovery idempotente, ENOSPC e compatibilità delle versioni.
3. **COMPLETATO:** harness ripetibile `scripts/save_store_qualification.py`, report JSON minimizzato, directory temporanea sul volume selezionato, rilevamento fail-closed delle due regressioni di crash e smoke execution in CI su Ubuntu/Windows.
4. Qualificare su filesystem locali Windows e Android reali, quando i dispositivi/ambienti sono disponibili; eseguire test di interruzione/alimentazione soltanto su dati sacrificabili e con protocollo controllato.
5. Decidere esplicitamente se i filesystem di rete siano fuori supporto oppure implementare e testare semantiche specifiche.
6. Integrare UI per slot, backup, recovery e messaggi d'errore nel progetto engine, non nel kernel autorevole.

**Gate:** non dichiarare supporto o power-loss safety per una piattaforma/filesystem senza test reali riproducibili. Se un device non è disponibile, lasciare il gate aperto e avanzare con harness e test automatici.

### Fase 2 — Benchmark comparabile e scelta del motore

Riferimenti normativi: documenti 34 e 73, decision log e requisiti hardware.

Ordine:
1. Definire profili Windows minimo e raccomandato generici; il riferimento hardware Windows del proprietario è ancora OPEN e deve essere fornito o approvato.
2. Usare il dispositivo Android di riferimento già registrato nel decision log soltanto quando fisicamente disponibile e autorizzato per i test.
3. Selezionare i candidati da confrontare in base alle specifiche e alle licenze effettive; nessuna dipendenza o servizio a pagamento senza consenso.
4. Costruire workload identici e build comparabili per ciascun candidato, con configurazioni e strumenti registrati.
5. Misurare frame time/pacing, FPS, CPU/GPU, RAM/VRAM, caricamenti, dimensione build, stabilità e consumi/temperature durante sessioni prolungate.
6. Pubblicare report ripetibili, dati grezzi, anomalie e limiti; nessuna conclusione da test non comparabili.
7. Scegliere autonomamente il motore con il miglior rapporto tra capacità, prestazioni, toolchain, licenze e costo totale; registrare trade-off e grado di confidenza. Se i benchmark fisici sono incompleti, distinguere scelta provvisoria da scelta verificata e mantenere aperte le qualificazioni mancanti.

**Gate:** la decisione tecnica è dell'agente e non richiede approvazione. La qualifica fisica su Windows/Android resta un requisito probatorio: non può essere simulata o dichiarata senza dispositivi e misure reali.

### Fase 3 — Fondazione del progetto di produzione

Dopo il gate motore:
1. Creare un progetto engine pulito, versionato e riproducibile da checkout pulito.
2. Definire versioni toolchain, layout, convenzioni, import pipeline, gestione asset, logging e debug.
3. Configurare build automatizzate e smoke test iniziali per Windows e Android.
4. Definire confini netti fra simulazione autorevole, adapter engine, presentazione e input.
5. Realizzare adapter reale per il contratto SimulationBridge, senza duplicare le regole del kernel.
6. Integrare persistenza con UI e lifecycle della piattaforma; mantenere migrazioni e recovery verificabili.
7. Aggiungere test d'integrazione e telemetria di sviluppo non invasiva.

**Gate:** il progetto di produzione si apre, compila e produce build minimali ripetibili da un checkout pulito; il bridge non altera determinismo o autorità del kernel.

### Fase 4 — Vertical slice giocabile end-to-end

Seguire la specifica `docs/13_VERTICAL_SLICE_SPEC.md`. Costruire un solo distretto denso e rappresentativo, non una mappa enorme vuota.

La slice deve dimostrare, in un ciclo coerente:
- avvio, creazione/selezione del personaggio, input, movimento, camera e collisioni;
- spazi esterni e interni, accessi e oggetti interagibili;
- NPC persistenti con bisogni, routine, attività, memoria e conseguenze non onniscienti;
- almeno un ciclo di lavoro/retribuzione e interazioni sociali con relazioni persistenti;
- tempo, giorno/notte, meteo e uno spostamento/servizio di trasporto;
- UI leggibile, feedback, animazioni/audio essenziali e accessibilità di base;
- salvataggio, chiusura, riavvio e caricamento con recovery verificata;
- profiling e budget prestazionali misurati sui dispositivi target.

**Gate:** un giocatore esterno può completare il ciclo senza strumenti di sviluppo; i dati persistono; le funzionalità incluse rispettano criteri di accettazione e budget misurati. Il prototipo Python da solo non supera questo gate.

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

1. Gate/attività già pronta nella fase più iniziale non completata.
2. Se richiede hardware, credenziali, dati o prove non disponibili, registrare il limite e scegliere il successivo task indipendente; non chiedere approvazioni per decisioni interne.
3. Preferire attività con risultato end-to-end, criteri di accettazione chiari e test eseguibili.
4. Non produrre commit cosmetici, non rifare test/documentazione già validi e non aprire attività di fase successiva che dipendono da un gate non superato.
5. Se rimane soltanto una dipendenza esterna o una prova fisica non disponibile, preparare harness, criteri e documentazione; non simulare la prova e non fermare il lavoro indipendente.

## 5. Definizione universale di task completato

Un task passa a VERIFIED soltanto quando:
- codice/contenuto è presente e coerente con requisiti e decision log;
- test di regressione/accettazione coprono casi positivi, negativi e limiti;
- snapshot e integrità repository passano;
- suite completa e smoke test passano;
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
