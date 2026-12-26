# Roadmap operativa verso LIFE SIMULATION WORLD 1.0

> **Fonte di verità per l'ordine dei lavori.** La visione completa e la distinzione tra visione finale, vertical slice e release 1.0 sono in [PROJECT_COMPASS.md](PROJECT_COMPASS.md). Questa roadmap descrive dipendenze e gate: non riduce la visione al distretto di prova.

## 1. Regole di continuità

1. Leggere `SESSION_START.md`, `AGENTS.md`, `project-state.json` e [PROJECT_COMPASS.md](PROJECT_COMPASS.md). Non rileggere tutta la repository.
2. Verificare live HEAD, branch, PR, workflow e job sullo SHA esatto.
3. Partire dal primo task di produzione non completato e non bloccato.
4. Leggere solo il backlog, requisito, decisione, specifica, codice e test necessari a quel task.
5. Implementare un batch giocabile, eseguire verifiche proporzionate, aggiornare stato/handoff e committare direttamente su `main`.

DEC-038 delega le decisioni interne all'agente. Hardware, accesso esterno e prove fisiche mancanti sono limiti reali, non motivi per fermare il lavoro indipendente.

## 2. Stato operativo

Alla data dell'ultimo controllo:
- Godot 4.8 Standard/GDScript è il motore **provisional** approvato per il bootstrap (DEC-047); benchmark comparativo e qualifica target restano aperti.
- Esiste un prototipo 3D Godot con distretto, controller, camera, collisioni, casa/interior, oggetti interattivi, NPC, HUD/touch e clock/day-night.
- Il protagonista è una Person kernel-authoritative con identità stabile, presenza, needs, saldo, Market e consumabili. API revision 14 espone assunzione e ciclo WorkTask (creazione, avvio, progressione, pausa/ripresa, submission e payroll exactly-once) con read model detached e ownership verificata.
- La UI Godot del Market espone l'opportunità di assistente e i controlli del turno da 60 minuti; i bisogni, saldo e salario sono letti dal kernel, non replicati in un secondo contatore host-side.
- Godot smoke #117 sullo SHA `6a4bde1560ca6ad3916093205cf1a73d739fcb17`: Linux headless gameplay/save-load/SimulationBridge, Windows packaged export/sidecar e Android arm64 APK export sono tutti riusciti; CPython runtime/AAR #72 è riuscito sullo stesso SHA. Non è device acceptance Android.
- Fast #226, full reference matrix #655 (584 test) e CodeQL #659 sono passati sullo stesso SHA `a92db9c70f742677e7f65f4366d34cc32effb8c3` (Ubuntu 584; Windows 583 + uno skip intenzionale). Il commit documentale successivo ha reso stale il README: #656/#227 sono falliti al validator prima dei test; aggiornare i riepiloghi e ripetere i controlli.
- L'ultima baseline paired completata è #655/#659 a 584 test sullo SHA `a92db9c70f742677e7f65f4366d34cc32effb8c3`; inventario 584. L'export APK non prova runtime acceptance su dispositivo.

## 3. Fasi e criteri di uscita

### Fase A — Rendere nuovamente verificabile il prototipo di produzione

**Obiettivo:** un progetto Godot che importa, lancia il gameplay smoke e mantiene il loop già realizzato.

- Correggere errori GDScript e regressioni introdotti negli ultimi batch.
- Godot 4.8 headless editor import su Linux e Windows.
- Gameplay/save-load/SimulationBridge smoke su Linux e Windows.
- Windows x86_64 development export e lifecycle bundled CPython/sidecar.
- Android arm64 Gradle export con AAR/asset embedded sullo stesso SHA.
- Registrare i job separatamente: APK pass non implica gameplay smoke pass.

**Exit:** tutti i job di build e smoke richiesti passano sullo stesso SHA. Il gioco resta un prototipo, non una slice completa.

### Fase B — Un solo protagonista autorevole

**Priorità più alta dopo la stabilizzazione; il player Person/needs/Market sono già integrati, il lavoro è ora in integrazione UI e acceptance.**
- Creare/identificare il player come `Person` persistente con stable ID.
- Collegare posizione/location, bisogni e tempo alla persona kernel.
- Collegare wallet, ledger, spese, salari e turni al command path kernel esistente o estenderlo con un contratto minimo testato.
- Collegare lavoro e attività a Job/WorkTask e transazioni, non a un contatore locale.
- Salvare/caricare la stessa identità tramite SimulationPersistence/SaveStore e ricostruire l'attore Godot.
- Migrare i salvataggi host v1 in modo compatibile e non duplicare bilanci o progressi.

**Exit:** stesso person ID e stato economico/needs/job sopravvivono a save/load; un comando ripetuto non duplica gli effetti; HUD legge il read model del player kernel.

### Fase C — Ciclo quotidiano integrato

- Negozi, prodotti, prezzi, stock, acquisto e inventario del giocatore.
- Consumo prodotti e attività domestiche attraverso regole kernel.
- Almeno un percorso di lavoro con task, prerequisiti, durata, interruzione, completamento e pagamento.
- Una seconda attività remunerata o alternativa di vita.
- Spese ricorrenti essenziali, abitazione e accesso agli oggetti/servizi.
- Feedback leggibile e opportunità contestuali, non solo un menu di comandi.

**Exit:** giornata breve giocabile senza tool developer, con azioni, costi, progressi ed eventi persistenti.

### Fase D — Società e NPC

- Player social commands e relazioni asimmetriche persistenti.
- Dialogo contestuale scritto/strutturato; memoria e conoscenza non onnisciente.
- Più NPC con schedule, bisogni, lavoro, viaggio e obiettivi distinti.
- Interazioni sociali ed eventi che cambiano fiducia, familiarità, affinità e memoria.
- Famiglie, household e caregiving distinti; consenso adulto per interazioni intime.
- Nessun NPC deve dipendere dal player per continuare la propria routine.

**Exit:** incontro e scelta sociale modificano il mondo e restano coerenti dopo tempo, uscita e caricamento.

### Fase E — Vertical slice integrata

Ampliare il distretto esistente, non ricostruirlo:
- blocchi, facciate, edifici pubblici, retail/service, workplace, case e interni distinti;
- interazione contestuale, accesso, proprietà e stato degli oggetti;
- cast di 12–20 NPC nominati come target di slice, più popolazione di sfondo astratta se il budget lo consente;
- routine, lavoro, acquisti, inventario, relazioni, giorno/notte, meteo e mobilità;
- salvataggi multipli, autosave, chiusura/riavvio, migrazione e recovery;
- animazioni, audio, UI, accessibilità e localizzazione essenziali.

**Exit:** giornata coerente, senza debug menu, che dimostra insieme movimento, NPC autonomi, lavoro/reddito, acquisto, relazione, ambiente e persistenza.

### Fase F — Espansione sistemi e mondo

Dopo la slice: più quartieri e tipologie di insediamento, regioni, biomi e generazione modulare; streaming regionale e simulazione LOD; professioni, proprietà, imprese, trasporti, salute, fasi della vita, famiglie, legge e conseguenze. Ogni feature di release deve avere un uso giocabile integrato, non soltanto un modello dati.

### Fase G — Qualificazione e release 1.0

- Matrice requisiti: ogni requisito incluso è VERIFIED, gli esclusi sono esplicitamente DEFERRED/REJECTED e motivati.
- Build Windows e Android riproducibili, installabili e aggiornabili.
- Acceptance fisica Windows e Android, inclusi POCO F7 e profili minimi supportati.
- Profiling sustained: frame-time p50/p95/p99, CPU/GPU, memoria, streaming, termiche Android, storage e batteria.
- Soak test, crash triage, save migration/recovery, accessibilità, localizzazione, sicurezza e privacy.
- Asset manifest completo e revisione licenze; nessun asset di provenienza incerta.
- Release notes, istruzioni utente, supporto ai salvataggi e rollback.

**Exit:** gioco coerente e distribuibile sui target, scope 1.0 documentato, nessun blocker critico, tutte le prove richieste riferite alle build finali. La pubblicazione su store resta azione dell'intestatario dell'account.

## 4. Criteri universali di completamento

Un task diventa:
- **PROPOSED:** idea non adottata;
- **APPROVED:** decisione di design/tecnica adottata;
- **IMPLEMENTED:** codice/contenuto presente ma non ancora sufficientemente verificato;
- **VERIFIED:** criterio di accettazione ripetibile superato su evidenza identificata;
- **DEFERRED:** rinviato esplicitamente senza essere considerato risolto;
- **OPEN/BLOCKED:** prova o decisione mancante.

Una funzione non è VERIFIED perché esiste un documento, perché il Python kernel la implementa o perché il packaging dell'applicazione è riuscito.

## 5. Regole di selezione e test

- Priorità al codice di produzione che rende il gioco più giocabile; almeno 70% dell'effort sul gioco reale fino alla vertical slice.
- Batch coerenti; niente commit solo documentali se esiste un task gameplay pronto.
- Modifica localizzata: parse/compile + test mirato.
- Modifica Godot: headless import + gameplay smoke + export rilevante.
- Modifica bridge/kernel/persistenza ad alto rischio: suite completa e matrice cross-platform al gate.
- Modifica documentale: snapshot freshness + integrity validator.
- Nessun polling ripetuto; annotare CI queued/running e continuare.
- Non dichiarare una prova su device, prestazioni, termiche o UI manuale senza hardware/evidenza.

## 6. Fonti autorevoli

- Visione, scope e architettura: `PROJECT_COMPASS.md`.
- Regole operative: `AGENTS.md`.
- Stato compatto e prioritario: `SESSION_START.md`.
- Stato strutturato ed evidenze: `project-state.json`.
- Decisioni: `docs/06_DECISION_LOG.md`.
- Requisiti: `docs/05_REQUIREMENTS.md`, `docs/12_ACCEPTED_QUESTIONNAIRE_BASELINE.md`.
- Specifica slice: `docs/13_VERTICAL_SLICE_SPEC.md`.
- Backlog: `docs/28_IMPLEMENTATION_BACKLOG.md`.
- Matrice: `docs/29_VALIDATION_MATRIX.md`.
- Implementazione del bridge: `docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md`.
- Handoff: `CONTINUATION.md`; prompt evergreen: `NEW_CHAT_PROMPT.md`.
- I singoli documenti numerati 1–76 sono specifiche di dettaglio da aprire soltanto quando il task le richiede.
