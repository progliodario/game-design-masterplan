# Roadmap operativa verso LIFE SIMULATION WORLD 1.0

> **Fonte canonica dell'ordine di sviluppo.** La visione e i confini di prodotto sono in [PROJECT_COMPASS.md](PROJECT_COMPASS.md); i task eseguibili sono in [docs/28_IMPLEMENTATION_BACKLOG.md](docs/28_IMPLEMENTATION_BACKLOG.md); le prove richieste sono in [docs/29_VALIDATION_MATRIX.md](docs/29_VALIDATION_MATRIX.md). Questa roadmap non sostituisce né restringe il masterplan o la baseline approvata Q01–Q40.

## 1. Strategia di prodotto

Costruire prima un'esperienza di vita quotidiana completa, credibile e persistente in uno spazio contenuto; dimostrarla come vertical slice; quindi espandere la stessa esperienza a una **regione giocabile**, non fermarsi a un solo quartiere. La crescita del mondo deve seguire sistemi giocabili, contenuti e misure reali, non un elenco di feature isolate.

Principi vincolanti:

1. **Outcome-first:** ogni batch deve produrre una nuova scelta, attività, conseguenza o miglioramento percepibile dal giocatore. I soli modelli dati, placeholder e documenti non contano come gameplay completato.
2. **Una sola simulazione autorevole:** Python kernel e SimulationBridge governano regole, identità, denaro, bisogni, relazioni, inventario, lavoro, eventi e persistenza. Godot presenta il mondo, raccoglie input e rende leggibili gli esiti; non replica la logica di dominio.
3. **La slice non è il prodotto:** la vertical slice prova densità e integrazione in un quartiere; la 1.0 deve offrire un'esperienza regionale con più ambienti collegati.
4. **Nessuna riduzione silenziosa:** Q01–Q40 e le decisioni approvate restano baseline. Una voce non inclusa in 1.0 deve essere esplicitamente marcata DEFERRED o REJECTED, con motivazione e impatto.
5. **Qualità fin dall'inizio:** usabilità, prestazioni, accessibilità, presentazione, audio e robustezza dei salvataggi si verificano durante prototipo e slice, non soltanto alla beta.
6. **Decisioni autonome:** DEC-038 delega le decisioni interne. Non introdurre owner gate; restano esterni soltanto limiti reali come hardware non disponibile, spesa vietata, credenziali e pubblicazione/account.

## 2. Baseline verificata e limiti attuali

Ultimo checkpoint live riconciliato: 1 gennaio 2027.
- `main` HEAD: `b810f87ac8e50b16da908ce3f3741c1ee4d0206c`; unico branch `main`, zero PR e issue aperte.
- Fast #378 e CodeQL #812: PASS sullo SHA corrente `b810f87ac8e50b16da908ce3f3741c1ee4d0206c`.
- Godot #213: Linux headless gameplay/save-load/SimulationBridge smoke, Windows x86_64 development export e Android arm64 debug APK PASS sullo stesso SHA; CPython AAR #170 PASS sullo stesso SHA.
- Baseline congiunta full CI #724 + CodeQL #793: 593 test/10 job PASS sullo stesso SHA `b7fafbc6660c3156a17c25177a3ea82a082479c3`.
- Matrice reference più recente #733: 593 test/10 job PASS sullo SHA `099a741dbd82c8de94545ac4973b7ccf82fc2c64`; CodeQL #811 sullo stesso SHA è stato cancellato e non costituisce una coppia congiunta.
- Godot #206 e CPython AAR #163 hanno verificato Linux, Windows e Android sullo SHA `14bb838e4116eb45da1882374ebba47c8a665326`; la guida giornaliera è inoltre re-esercitata negli smoke successivi.
- Lo smoke sociale corrente filtra interazioni registrate per partecipazione, presenza e target; lo smoke storage verifica messaggi per sei rifiuti canonici e capacità residua. Android/Windows device acceptance e profiling reale restano aperti.
- Queste prove dimostrano un prototipo e pacchetti di sviluppo, **non** una vertical slice, runtime su telefono fisico, GUI Windows accettata, prestazioni sostenute, termiche, batteria, install/upgrade o recovery a seguito di interruzione reale.

Funzioni player già integrate: Person persistente, presence, bisogni kernel-authoritative, wallet/ledger, Market, WorkTask/payroll idempotente, inventario multi-contenitore, pasti da dispensa, dialogo con Luca/Ada/Marta, storia di interazioni event-backed, guida giornaliera e feedback storage localizzato.

Restano aperti: il ciclo storage completo (categorie/unità più ampie e prova end-to-end di cross-container/save-load nel gioco; il selettore quantità è coperto dallo smoke #213 e il retry dopo restore dalla matrice #733 sullo SHA precedente), una giornata end-to-end leggibile con routine, travel, socialità, turni, reddito e save/load; branching narrativo; recovery/fault injection SaveStore v2; persistenza appearance/trasformazioni; espansione di presence/interiors e continuità NPC; vertical slice; mondo regionale; acceptance e profiling su hardware reale. La precedente anomalia grafica Android a bande resta non diagnosticata senza riproduzione, SHA APK, device, OS/GPU e logcat.

## 3. Contratto minimo della release 1.0

La prima release deve essere un gioco distribuibile, offline e single-player, su Windows e Android, con una **regione coerente e realmente esplorabile** che includa almeno:

- più quartieri collegati: un nucleo urbano denso, aree residenziali/periferiche e una zona naturale o rurale raggiungibile;
- interni, luoghi pubblici, servizi, negozi e luoghi di lavoro con accessi e affordance significativi;
- più percorsi di vita utilizzabili: lavoro e reddito, studio/formazione, relazioni, abitazione/economia, esplorazione e tempo libero;
- società persistente: NPC nominati e popolazione di sfondo, routine autonome, dialogo contestuale, relazioni multidimensionali e una prima rete di famiglia/cura;
- economia quotidiana coerente: acquisti, consumi, inventario/archiviazione, compensi, costi abitativi e servizi;
- tempo, giorno/notte e meteo, con effetti verificabili su alcune attività; conseguenze sociali, economiche e di accesso;
- almeno due modalità di mobilità effettivamente giocabili, non soltanto selezioni decorative o dati nel kernel;
- slot di salvataggio multipli, autosave, migrazione e recupero qualificati, senza perdere o duplicare lo stato autorevole;
- direzione artistica coerente, animazioni contestuali, audio ambientale, UI leggibile, accessibilità e localizzazione essenziali;
- contenuti adulti solo tra personaggi adulti e con consenso esplicito, specifico, attuale e revocabile.

Il perimetro regionale è una soglia di esperienza, non un numero arbitrario di km², edifici o NPC. Le quantità saranno derivate da densità, tempi di viaggio, streaming/LOD e profiling su hardware identificato. In 1.0 alcune carriere saranno simulate in profondità; le altre potranno avere copertura data-driven più leggera. Il traguardo di centinaia di professioni e l'estensione planetaria restano ambizioni di lungo periodo, non promesse quantitative non misurate. Nessuna esclusione può contraddire i requisiti accettati senza una decisione tracciata.

Multiplayer, servizi online persistenti e account cloud restano DEFERRED: non sono necessari per la promessa single-player offline della 1.0.

## 4. Gate ordinati

### Gate 0 — Baseline riproducibile del prototipo (raggiunto nei limiti dichiarati)

Mantenere import Godot, scene e build riproducibili; preservare il player/kernel loop già dimostrato. Le evidenze #163/#118 sono baseline gameplay/packaging su SHA precedente; Fast #289 e CodeQL #722 attestano il checkpoint repository precedente all'attuale riallineamento documentale (fd636). Non promuovere il prototipo a vertical slice.

### Gate 1 — Vita quotidiana giocabile e leggibile (prossimo gate di produzione)

Consegnare, in batch coerenti:
- interazioni sociali contestuali con scelte reali, precondizioni, esiti e possibilità di rifiuto; leggere le relazioni dal kernel e mostrare feedback prima/dopo senza inventare incrementi locali;
- inventario/storage con più prodotti e contenitori, quantità, peso/capacità, permessi, errori comprensibili, trasferimenti e round-trip verificabili;
- integrazione di pasti, riposo, igiene, lavoro, Market, clock e interazioni in una giornata con obiettivi liberi e conseguenze persistenti;
- onboarding, feedback di azione, stato e affordance chiari su touch e desktop.

**Exit:** il giocatore può comprendere cosa può fare, scegliere tra alternative, vedere l'esito reale e completare un ciclo quotidiano coerente senza menu debug. Il kernel resta l'autorità.

### Gate 2 — Persistenza affidabile prima della scala

- Fault injection su ogni fase rilevante di SaveStore envelope v2, scrittura, sostituzione, backup e ripristino.
- Verificare che un'interruzione non cancelli l'ultimo slot valido e che il recupero non dichiari successo senza dati durevoli.
- Multi-slot, autosave, riavvio, force-stop, migrazione host v1 e idempotenza delle azioni ritentate.
- Estendere la persistenza a appearance e trasformazioni degli oggetti senza spezzare l'atomicità mondo/player.

**Exit:** test ripetibili dimostrano che il salvataggio valido precedente resta recuperabile dopo interruzioni simulate; migrazione, caricamento e retry non duplicano denaro, lavoro, oggetti o relazioni. La qualifica fisica di storage resta separata.

### Gate 3 — Vertical slice integrata

Un singolo quartiere denso deve dimostrare un giorno significativo dall'inizio alla fine: player controllabile, luoghi/interiori, NPC autonomi, dialogo e conseguenze, lavoro/reddito, acquisti/consumo, inventario/storage, tempo/meteo, mobilità, save/load e presentazione coerente. Applicare la [specifica della vertical slice](docs/13_VERTICAL_SLICE_SPEC.md).

**Exit:** percorso end-to-end ripetibile su build Windows e Android; test smoke automatici e sessione umana senza strumenti developer; misure prestazionali associate a hardware nominato; nessun blocker critico di progressione o corruzione nota.

### Gate 4 — Espansione a regione

Espandere l'area senza perdere la densità della slice: più quartieri collegati, core urbano, aree residenziali/periferiche e ambiente naturale/rurale. Introdurre streaming, LOD di simulazione, interni, mobilità e persistenza NPC fuori dall'area attiva. Le transizioni devono conservare identità, routine, relazioni, economia e stato degli oggetti.

**Exit:** viaggi e attività attraversano le aree in modo continuo; uscire e rientrare non resetta la società; i limiti di densità sono dimostrati su profili hardware reali.

### Gate 5 — Profondità dei sistemi e percorsi di vita

Approfondire professioni, studio/formazione, skill, relazioni/famiglia/cura, abitazioni, spese, imprese, servizi, mobilità, ambiente e conseguenze. Selezionare pochi percorsi profondi e rappresentare il resto tramite dati e simulazioni aggregate coerenti; nessuna professione è “completa” solo perché esiste un record.

**Exit:** i percorsi selezionati producono cicli di gioco completi, progressione e conseguenze; le aree più leggere restano credibili e non interrompono la simulazione.

### Gate 6 — Alpha e content lock

Mappare ogni requisito Q01–Q40 e ogni requisito derivato a una decisione, implementazione e prova. Classificare ciascuna voce 1.0 come INCLUDED, DEFERRED o REJECTED con motivazione, impatto e dipendenze. Chiudere licenze/provenienza, catalogo asset, UI, audio, accessibilità, localizzazione e profili hardware. Nessuna feature approvata deve sparire per omissione.

### Gate 7 — Beta, release candidate e 1.0

Verificare install/upgrade e sessioni prolungate su Windows e Android; salvataggi/migrazioni/recovery; input; prestazioni sustained (frame-time p50/p95/p99 e spike, CPU/GPU, RAM/VRAM, caricamento/streaming, termiche e batteria Android); compatibilità; accessibilità; localizzazione; audio; licenze; sicurezza/privacy e documentazione utente.

**Exit:** scope 1.0 regionale documentato, criteri inclusi superati sulle build candidate, nessun blocker critico noto, rollback e release notes pronti. Pubblicazione su store e azioni dell'account restano del proprietario.

## 5. Regole di avanzamento e stato

- Un gate si chiude solo con prove riferite a commit/build e criteri specifici; il design APPROVED non equivale a IMPLEMENTED o VERIFIED.
- In mancanza di hardware si continua tutto il lavoro indipendente e si lascia OPEN la sola qualifica fisica.
- Il profiling parte dal prototipo e cresce con la scala: non si rimanda la scoperta dei colli di bottiglia alla beta.
- Per cambi documentali: snapshot e integrity validator; per Godot: import/build e smoke pertinenti; per bridge/persistenza ad alto rischio: test mirati e matrice completa al gate.
- DEC-046 mantiene almeno il 70% dell'effort sul gioco reale fino alla vertical slice. Una richiesta esplicita del proprietario di riallineare roadmap/architettura/documentazione rende quel lavoro il deliverable primario della sessione; terminato il riallineamento, il default torna al gameplay.

## 6. Fonti canoniche

- Visione/scope: [PROJECT_COMPASS.md](PROJECT_COMPASS.md), [docs/01_MASTERPLAN_IT.md](docs/01_MASTERPLAN_IT.md), [Q01–Q40](docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md).
- Decisioni: [docs/06_DECISION_LOG.md](docs/06_DECISION_LOG.md).
- Task: [docs/28_IMPLEMENTATION_BACKLOG.md](docs/28_IMPLEMENTATION_BACKLOG.md).
- Accettazione: [docs/29_VALIDATION_MATRIX.md](docs/29_VALIDATION_MATRIX.md), [docs/13_VERTICAL_SLICE_SPEC.md](docs/13_VERTICAL_SLICE_SPEC.md).
- Stato e ripresa: [project-state.json](project-state.json), [SESSION_START.md](SESSION_START.md), [CONTINUATION.md](CONTINUATION.md), [AGENTS.md](AGENTS.md).
