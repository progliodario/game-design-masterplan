# Implementation Backlog — registro operativo

> La visione e il significato della release 1.0 sono definiti in [PROJECT_COMPASS.md](../PROJECT_COMPASS.md); la sequenza dei gate è in [ROADMAP_TO_COMPLETION.md](../ROADMAP_TO_COMPLETION.md). Questo backlog elenca il prossimo lavoro implementabile, non ogni sistema della visione.

## 1. Regole

- Main-only; commit diretti su `main` con expected SHA. Nessun branch/PR.
- Produzione Godot e contenuti giocabili prima di ulteriori feature reference-only.
- Kernel Python = autorità dei dati e regole; Godot = input, mondo visivo, rendering e interazione.
- Un solo player Person kernel-authoritative. Non accettare portafogli o bisogni duplicati come architettura finale.
- Ogni task indica un risultato di gameplay e una prova; non aumentare i conteggi test senza valore.
- Non confondere design APPROVED con implementazione VERIFIED.

## 2. P0 — Stabilizzazione del prototipo (prima priorità)

| ID | Task | Stato / dipendenza | Accettazione |
|---|---|---|---|
| P0-001 | Correggere parse error in `main.gd::_build_house` (tre chiamate interazione non indentate) | **Completato e verificato:** Godot #117 Linux/Windows gameplay/save-load/sidecar e Android APK export pass | Il workflow exact-SHA include parse-check esplicito e acceptance gameplay. |
| P0-002 | Godot 4.8 Windows export, Android arm64 APK e CPython runtime/AAR sullo SHA corrente | **VERIFIED:** Godot #163 e CPython #118 PASS sullo SHA `0c392a0e78bcbdd23e2452947acbc1ed5952adb7`; Fast #283 e CodeQL #716 PASS sullo stesso SHA. | Linux gameplay smoke, Windows packaged sidecar lifecycle e Android arm64 APK export; device acceptance separata e ancora OPEN. |
| P0-003 | Regressioni player movement/touch, humanoid/animation, home interactions, day-night, Luca social e slot persistence | **VERIFIED per i percorsi coperti:** Godot #163 exact-SHA smoke | Include pantry bulk round-trip, tre pasti da dispensa, social greeting/co-location, SaveStore e migrazione; non sostituisce GUI/device playtest. |

## 3. P1 — Protagonista e dati autorevoli (critical path)

| ID | Task | Risultato giocabile | Prova |
|---|---|---|---|
| P1-001 | Creare un'identità Person stabile per il player e conservarne lo stable ID | **IMPLEMENTED; identità/read model verificati:** bootstrap stabile `player-protagonist`, backfill legacy-slot e read_person sono integrati; Godot #163 exact-SHA smoke esercita il player kernel e gli slot/save-load. | Estendere presenza e transizioni a più aree/interiori; transform/appearance completi restano in P1-006. |
| P1-002 | Completare il player command/read-model path per needs, location, money e activity | **Kernel-authoritative e integrato:** Person, needs, presence, Market, inventory, WorkTask/payroll e storage API16 sono esposti tramite bridge/read model. Godot #163 exact-SHA smoke copre i percorsi player inclusi; Fast #286, full matrix #676 e CodeQL #719 pass sul checkpoint df99985. Device acceptance aperta. | Precondizioni, ownership, idempotenza, 0–100 clamping, energia coerente, nessun side effect duplicato; completare exact-SHA matrix e smoke multi-platform. |
| P1-003 | Collegare wallet e pagamenti al ledger kernel | Acquisti e payroll WorkTask passano dal ledger kernel; spese ricorrenti/housing e ulteriori scenari economici restano aperti | Riconciliazione, fondi insufficienti, retry e reload. |
| P1-004 | Sostituire needs/decay locale con needs kernel | **IMPLEMENTED:** HUD e attività collegate leggono/aggiornano needs kernel; smoke copre pasti e conseguenze sociali. | Estendere acceptance su tick, pausa, tempo offline/load e assenza di decrementi duplicati. |
| P1-005 | Collegare lavoro player a Job/WorkTask | **API16 e UI Market implementate:** contratto, task 60 min, progressione, pausa/ripresa, submission e payroll exactly-once. Il precedente smoke #124 aveva verificato il task attivo; il gate corrente #163 passa Linux/Windows/Android sullo SHA 0c392a0e, con AAR #118. | Estendere acceptance a fallimenti/annullamento, retry idempotente dopo restore e salvataggi su più slot; device acceptance Android separata. |
| P1-006 | Unificare save/load del player e mondo attraverso SimulationPersistence | **IMPLEMENTED, crash qualification OPEN:** SaveStore envelope v2 memorizza kernel world + player position/yaw/door in un record checksummed; migrazione host v1 mantenuta. Godot #163 passa smoke/save/load. | Fault injection su interruzioni, recovery end-to-end, multi-slot, inventory/storage completo e appearance/object transforms. |

## 4. P2 — Economia e giornata giocabile

| ID | Task | Risultato giocabile | Prova |
|---|---|---|---|
| P2-001 | Negozi contestuali: catalogo, prezzi, apertura, stock e acquisto | **VERIFIED nel Godot #163 exact-SHA smoke:** catalogo kernel, UI Market, acquisto/consumo groceries, saldo e inventario. | Estendere acceptance a fondi insufficienti, peso, stock esaurito, retry e save/load su tutti i target. |
| P2-002 | Inventario personale, peso/consumo e dispensa | **IMPLEMENTED e smoke-tested:** pannello zaino, peso/capacità, deposito/prelievo singolo e bulk, pasto fallback da dispensa; Godot #163 exact-SHA. | Estendere multi-container, edge case, error feedback, restore e ciclo completo degli oggetti. |
| P2-003 | Collegare cucina/doccia/letto/divano alle azioni di dominio | **Parziale e kernel-backed:** sleep/shower/relax usano needs kernel; cucina consuma da zaino o dispensa, incluso fallback testato in Godot #163. | Estendere interazioni contestuali e feedback, verificare outcome/needs e mantenere le regole nel kernel. |
| P2-004 | Task di lavoro per almeno una professione | **IMPLEMENTED:** contratto, WorkTask 60 min, progressione, pausa/ripresa, submission e payroll exactly-once; save/load task attivo coperto dal precedente smoke #124. | Estendere fallimenti/annullamento, retry dopo restore e progressione skill nel gameplay. |
| P2-005 | Spese ricorrenti e housing essenziale | Il denaro sostiene una vita, non solo un contatore | Ledger, arrears e salvataggio coerente. |

## 5. P3 — Relazioni e società

| ID | Task | Risultato giocabile | Prova |
|---|---|---|---|
| P3-001 | Azioni sociali player via SimulationBridge | **IMPLEMENTED in forma iniziale:** saluto player→Luca kernel-backed, co-location e social need consequence verificati in Godot #163. | Estendere UI contestuale a più azioni kernel-supported, esiti direzionali e feedback leggibile. |
| P3-002 | Relazioni persistenti del player | **OPEN:** collegare read model e valori direzionali alle schermate/feedback di gioco. | Save/load, asimmetria, cambiamento per azione e continuità. |
| P3-003 | Conversazione contestuale e interfaccia contatti | NPC reagiscono a contesto, conoscenza e storia | No-omniscience, memoria e localizzazione. |
| P3-004 | Aumentare il cast e autonomia | NPC distinti per bisogni, agenda e obiettivi | Continuità di identità, routine e LOD. |

## 6. P4 — Vertical slice visiva e di contenuto

- Integrare più edifici, negozi, servizi, workplace, spazi pubblici e interni con accessi differenti.
- Rendere il protagonista personalizzabile e completare i modelli umanoidi/rig/animazioni prioritari.
- Aggiungere audio, ambience indoor/outdoor, feedback, UI per inventario, finanze, mappa, telefono e relazioni.
- Collegare meteo e trasporti al gameplay, includendo almeno una mobilità non pedonale visibile.
- Ampliare il quartiere con NPC, eventi, oggetti e conseguenze persistenti.
- Completare autosave rotation, slot UI, error messages, recovery e migrazioni.

**Gate slice:** un giorno breve giocabile senza debug tool; movement, almeno un interno, un NPC autonomo, lavoro/reddito, acquisto/consumo, relazione, tempo/meteo, mobilità e save/load funzionano insieme.

## 7. P5 — Qualificazione piattaforme e release

- Android: AAR build → integrated APK exact-SHA → runtime/device acceptance; sono tre gate separati.
- Windows: packaged build, avvio GUI, controlli, installazione/aggiornamento, lungo periodo.
- Profiling su hardware nominato; frame-time percentiles, CPU/GPU, memoria, termiche, storage e batteria.
- Accessibilità, localizzazione IT/EN, asset provenance/licensing, security/privacy, crash/recovery.
- Scope release 1.0 mappato uno-a-uno sui requisiti; esclusioni motivate esplicitamente.

## 8. Sistemi già presenti nel reference kernel

La reference documenta e testa un ampio insieme di regole: persone/identità, clock/eventi, needs e routine NPC, commutes e percorsi, relazioni/famiglie/consenso, lavoro/task/skills, ledger e business, prodotti/inventario/trasferimenti/storage, leases/household/utility, meteo e transizioni, veicoli/fuel/wear/repairs, trasporto pubblico/tariffe/pass, access control e incidenti, SaveStore e SimulationPersistence, memoria NPC con provenienza e dipendenza delle prove.

**Regola:** prima di aggiungere un sistema nel kernel, verificare se esiste già. La priorità è esporre in modo sicuro la parte necessaria al gameplay e costruire la rappresentazione 3D/UX. Il codice e i test hanno precedenza rispetto a questa lista riepilogativa.

## 9. Non-blocker esterni da mantenere tracciati

- POCO F7: target Android high-reference, non baseline di prestazioni superate.
- Windows reference hardware: ancora da definire.
- Bande orizzontali Android: riproduzione, logcat e renderer/device comparison necessari prima di attribuire causa.
- GUI Windows e acceptance fisica Android: non deducibili da headless CI o APK export.
- Licenze e provenienza: nessun asset di terzi va promosso a release senza record verificato.

## 10. Criterio di completamento

Ogni elemento ha una sola etichetta operativa: OPEN, BLOCKED, PROPOSED, APPROVED, IMPLEMENTED, VERIFIED o DEFERRED. Il passaggio a VERIFIED richiede codice presente, prova identificata sullo SHA/build appropriato, documentazione coerente e limiti residui espliciti.
