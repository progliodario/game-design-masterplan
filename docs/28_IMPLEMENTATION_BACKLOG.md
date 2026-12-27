# Implementation Backlog — registro operativo

> Il backlog contiene attività di produzione e criteri di uscita. La direzione 1.0 è in [PROJECT_COMPASS.md](../PROJECT_COMPASS.md); l'ordine e le dipendenze sono in [ROADMAP_TO_COMPLETION.md](../ROADMAP_TO_COMPLETION.md). Non confondere design APPROVED, codice IMPLEMENTED e prova VERIFIED.

## 1. Regole di lavoro

- Default production-first DEC-046: almeno il 70% dell'effort sul gioco reale fino alla vertical slice.
- Batch per outcome giocabili, non per numero di file/sistemi. Il reference kernel si amplia soltanto per un blocco gameplay concreto.
- DEC-038 permette di decidere e modificare scope/priorità interne senza chiedere approvazioni.
- Ogni task ha un criterio di accettazione visibile al giocatore e una prova ripetibile.
- Hardware mancante non blocca attività indipendenti e non autorizza prove inventate.

## 2. P0 — Baseline e regressioni del prototipo (mantenimento)

| ID | Task | Stato / prova | Residuo |
|---|---|---|---|
| P0-001 | Godot 4.8 project import, build e avvio scene | **VERIFIED per i job coperti** da Godot #163 sullo SHA 0c392a0e78bcbdd23e2452947acbc1ed5952adb7 | Mantenere smoke dopo cambi scena/controller/bridge. |
| P0-002 | Windows x86_64 packaged development export + CPython/sidecar lifecycle | **VERIFIED CI** con Godot #163 sullo stesso gameplay SHA | Windows GUI acceptance/install/upgrade su PC reale ancora OPEN. |
| P0-003 | Android arm64 debug APK e CPython AAR integrato | **VERIFIED packaging CI**: CPython #118 AAR consumato da Godot #163 sullo stesso gameplay SHA | Runtime/lifecycle su emulatore o device, install/upgrade e visual rendering fisico OPEN. |
| P0-004 | Movimento/camera/touch, casa, interazioni, day-night, Luca, player/save/load, pantry e social greeting | **VERIFIED nei percorsi smoke coperti** da Godot #163 | Non equivale a GUI acceptance né a slice completa; preservare regressioni. |
| P0-005 | Documentazione e integrità del checkpoint precedente | Fast #289 + CodeQL #722 PASS sul checkpoint repository pre-revisione fd636ba23972f860120c58436176ca7ae4b5a8b2; full matrix #676 / CodeQL #719 PASS sul precedente SHA df99985db4d8ee2d5373ed409b05fb7885dd0e65 | La nuova revisione documentale richiede nuova Fast/CodeQL sul commit creato. |

## 3. P1 — Rendere la giornata giocabile e comprensibile (prossimo lavoro)

| ID | Task | Criterio di completamento |
|---|---|---|
| P1-001 | Dialogo contestuale player↔Luca | **Implementato nel batch API17, validazione exact-SHA pending:** pannello player-selected, opzioni/precondizioni kernel-backed, rifiuti spiegati, outcome e relazioni direzionali prima/dopo. Da generalizzare agli altri NPC e al dialogo contestuale/branching. |
| P1-002 | Feedback relazionale | **Implementato per Luca nel batch API17, validazione pending:** leggere prima/dopo dal read model autorevole; mostrare cambiamenti direzionali reali e ragione dell'eventuale rifiuto; co-location/accesso rispettati; retry idempotente. Estendere il modello alla rete NPC. |
| P1-003 | Generalizzare dialoghi e socialità a più NPC | Estendere il pannello al roster NPC, usando `read_social_context` per ogni coppia, profili/knowledge/memorie pertinenti e percorsi d'azione distinti; nessun effetto cosmetico o dominio locale in GDScript. |
| P1-004 | Inventario multi-prodotto e multi-container | Consultare container accessibili; trasferimenti singoli e bulk con quantità, peso/capacità, permessi, validazione atomica e feedback di errore; verificare round-trip e assenza di duplicazioni. |
| P1-005 | Giornata domestica/lavorativa coerente | Pasti, riposo, igiene, socialità, spostamento, turno, Market e clock si incastrano in una giornata; bisogni e denaro restano kernel-authoritative e non diventano un ciclo punitivo. |
| P1-006 | UX e onboarding | Nuovo giocatore comprende movimento, interazione, obiettivi liberi, stato/feedback e salvataggi su touch e desktop; niente debug menu necessario al percorso. |

**Gate P1:** una sessione breve permette di scegliere attività, interagire socialmente, lavorare, acquistare/consumare, gestire provviste e vedere conseguenze persistenti con UI comprensibile.

## 4. P2 — Persistenza, continuità e recovery (prima della scala)

| ID | Task | Criterio di completamento |
|---|---|---|
| P2-001 | Fault injection SaveStore envelope v2 | Interrompere ogni passaggio rilevante di scrittura/sostituzione/backup; il precedente record valido non viene distrutto; recovery deterministico e diagnostica esplicita. |
| P2-002 | Multi-slot, autosave e retry | Testare creazione, sostituzione, rotazione, cancellazione e caricamento slot; autosave concorrenti controllati; force-stop simulato; nessun falso successo. |
| P2-003 | Migrazione host v1 e compatibilità | Fixture legacy rappresentative; migrazione ripetibile; rollback/backup; errori non distruttivi. |
| P2-004 | Idempotenza dopo restore | Ripetere comandi con lo stesso idempotency key dopo save/load: nessun doppio pagamento, lavoro, consumo o trasferimento. |
| P2-005 | Appearance e trasformazioni oggetti | Salvare/ripristinare aspetto protagonista e transform degli oggetti persistenti senza introdurre una seconda autorità o rompere l'atomicità. |

**Gate P2:** l'ultimo slot valido resta leggibile dopo interruzioni simulate; migrazione e retry non alterano il saldo o duplicano effetti. La prova su storage fisico resta un gate separato.

## 5. P3 — Vertical slice

- Un quartiere denso con spazi pubblici, residenze, negozi/servizi, workplace e interni significativi.
- Player personalizzabile al livello previsto dalla slice; cast persistente e background agents con LOD.
- NPC con routine autonome, schedule e risposta a interruzioni; continuità uscendo/rientrando.
- Ciclo completo: esplora → scegli → svolgi attività → ottieni conseguenza → salva/ricarica.
- Lavoro/reddito, acquisti/consumi, inventario/storage, relazioni, tempo/meteo e almeno due modalità di mobilità giocabili.
- Direzione artistica coerente, animazioni contestuali, audio, UI e controlli Windows/touch.
- Sessione end-to-end ripetibile senza debug tooling, su build Windows e Android.

**Gate P3:** [docs/13_VERTICAL_SLICE_SPEC.md](13_VERTICAL_SLICE_SPEC.md) e [docs/29_VALIDATION_MATRIX.md](29_VALIDATION_MATRIX.md) superati.

## 6. P4 — Regione giocabile per la 1.0

- Connettere più quartieri, nucleo urbano, aree residenziali/periferiche e un ambiente naturale/rurale raggiungibile.
- Streaming e LOD spaziale/simulativo con limiti misurati; NPC lontani persistono tramite stato aggregato senza reset.
- Interni, servizi, accessi e viaggi coerenti tra quartieri; seconda modalità di mobilità pienamente giocabile mantenuta.
- Espandere la densità e la varietà senza sacrificare tempi di frame/load o continuità.

**Gate P4:** la regione è esplorabile con viaggi continui e stato persistente; dimensioni e popolazione derivano da profiling, non da numeri arbitrari.

## 7. P5 — Profondità dei percorsi di vita

- Diverse carriere approfondite con progressione, skill, orari, prerequisiti, retribuzione e interruzioni; ulteriori professioni data-driven/aggregate.
- Studio/formazione e apprendimento; relazioni asimmetriche, famiglie diverse, cura e household distinti.
- Abitazione, spese, beni, proprietà e attività economiche; opportunità, costi e conseguenze.
- Meteo, ambiente, trasporti, accesso pubblico/privato e conseguenze sociali/economiche/legali.
- Creator e personalizzazione, animazioni, audio e contenuti secondo baseline approvata; contenuti adulti solo per adulti consenzienti.

## 8. P6 — Alpha, beta e release 1.0

- Tracciabilità di Q01–Q40 e dei requisiti derivati: ogni elemento 1.0 INCLUDED, DEFERRED o REJECTED con motivazione.
- Windows/Android install/upgrade, GUI/device acceptance, lifecycle, soak e recovery.
- Profiling frame-time p50/p95/p99 e picchi, CPU/GPU, RAM/VRAM, storage, streaming, termiche e batteria Android.
- Accessibilità, localizzazione, audio, licenze/provenienza, privacy/sicurezza, crash triage, supporto e release notes.

## 9. Sistemi già disponibili nel reference kernel

Clock/event log, identità/person/NPC, bisogni, schedule/viaggi, relazioni/famiglie/consenso, lavoro/WorkTask, economia/ledger, inventory/storage, household/housing, meteo/traffico/veicoli/trasporto pubblico, accessi/conseguenze, SaveStore/SimulationPersistence, memoria/provenienza e content manifest. La presenza nel kernel non prova integrazione nel gioco: portare in produzione soltanto i contratti che sbloccano outcome di gameplay.

## 10. Limiti esterni non bloccanti

- Mancanza di un PC Windows di riferimento e di un device Android fisico per acceptance: registrare i dati mancanti, preparare script e continuare lavoro indipendente.
- Anomalia visiva Android a bande non riproducibile senza SHA APK, device, OS/GPU e logcat.
- Budget €0: usare asset originali/gratuiti con licenza tracciata; non introdurre dipendenze a pagamento.

## 11. Stati e completamento

Ogni task usa OPEN, BLOCKED, PROPOSED, APPROVED, IMPLEMENTED, VERIFIED o DEFERRED. VERIFIED richiede codice/contenuto presente, criterio ripetibile superato su SHA/build dichiarato e limiti residui espliciti. Un run su SHA precedente non certifica quello attuale. Le feature fuori scope 1.0 rimangono tracciate, non eliminate.
