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
| P0-003 | Android arm64 debug APK e CPython AAR integrato | **VERIFIED packaging CI**: CPython #127 e Godot #171 pass sullo stesso gameplay SHA `d2f050e1c9dde20b0f668fe6efdee0f1a5bc6852`; APK ha consumato l'AAR corrispondente | Runtime/lifecycle su emulatore o device, install/upgrade e visual rendering fisico OPEN. |
| P0-004 | Movimento/camera/touch, casa, interazioni, day-night, roster residenti, player/save/load, storage multi-container, clock/HUD e social dialogue | **Incremento multi-residente VERIFIED** da Godot #201 e CPython AAR #158 sullo SHA `9ebc2a1d9288b9bb09d87a54ddfa583ce9131c08`: Linux headless smoke, Windows packaged export/sidecar smoke e Android arm64 APK PASS. Non equivale a GUI/device acceptance né a slice completa. |
| P0-005 | Integrità repository, reference suite e sicurezza | Full matrix #697 (591 test/10 job), Fast #313 e CodeQL #746 PASS sullo SHA `2a21e66d7c793db8eee61ce507d40676fe90a629` | Mantenere trigger CI anche per modifiche ai test e attribuire ogni prova allo SHA esatto. |

## 3. P1 — Rendere la giornata giocabile e comprensibile (prossimo lavoro)

| ID | Task | Criterio di completamento |
|---|---|---|
| P1-001 | Dialogo contestuale player↔residenti | **Implementato e verificato nello smoke Godot #201:** lo stesso pannello player-selected si apre per Luca, Ada e Marta; ogni istanza legge il proprio `Person` e `read_social_context` con target ID dinamico. Opzioni/precondizioni e rifiuti restano kernel-backed; il comando selezionato viene instradato al residente attivo. Linux headless, Windows packaged export e Android arm64 APK PASS sullo SHA `9ebc2a1d9288b9bb09d87a54ddfa583ce9131c08` con AAR #158. |
| P1-002 | Feedback relazionale | **Verificato per Luca, Ada e Marta nello smoke Godot #201:** esiti player-selected e variazioni direzionali lette nuovamente dal kernel; familiarità +2 del protagonista verso Ada/Marta e variazioni reciproche per Luca; co-location, retry e chiusura/unpause preservati. |
| P1-003 | Generalizzare dialoghi e socialità a più NPC | **Roster multi-NPC IMPLEMENTED/VERIFIED:** controller parametrico per identità, nome, schedule, route, presenza e dialogo; roster iniziale Ada/Luca/Marta già presenti nel kernel. Il riepilogo delle ultime interazioni in presenza legge `read_memories` e mostra soltanto eventi `social.interaction_resolved` con provenienza `participant_event`, canale `in_person` e partecipazione sia del protagonista sia del residente attivo; espone orario/azione/esito senza attribuire pensieri o comprensione. Godot #213 Linux smoke, Windows export e Android arm64 APK PASS sullo SHA corrente `b810f87ac8e50b16da908ce3f3741c1ee4d0206c`. Restano branching narrativo e conseguenze sociali più profonde; niente regole di dominio locali in GDScript.
| P1-004 | Inventario multi-prodotto e multi-container | **Integrazione API18 e retry idempotente VERIFIED:** contenitori accessibili per edificio, zaino, dispensa, armadio e locker Market, trasferimenti singoli/bulk, peso/capacità e pasti. Godot #212 Linux/Windows/Android packaging e smoke PASS sullo SHA `20e9f4f167c98cf5a5fcf63fbc1a47cb0d8e237e`; lo smoke Godot verifica il riuso dello stesso command_id/payload dopo risposta di trasporto persa. La suite host copre il retry dello stesso trasferimento dopo save/load: il receipt ripristinato impedisce un secondo movimento; questa regressione passa nella matrice #733 sullo SHA precedente `099a741dbd82c8de94545ac4973b7ccf82fc2c64`. La HUD include un selettore quantità condiviso, azioni Riponi/Preleva e scorciatoie Tutti; Godot #213 verifica il clamp alla quantità disponibile sullo SHA corrente `b810f87ac8e50b16da908ce3f3741c1ee4d0206c`. Restano categorie/unità più ampie e qualificazione del ciclo di vita end-to-end nel gioco e su device.
| P1-005 | Giornata domestica/lavorativa coerente | **API19 attività temporizzate VERIFIED; giornata end-to-end ancora OPEN.** Doccia, sonno, relax, consumo e progressione lavoro sono kernel-owned. Godot #206 verifica 'Spunto per oggi' su Linux/Windows/Android packaging al commit `14bb838e4116eb45da1882374ebba47c8a665326`; Godot #213 re-esegue il pannello nel gameplay smoke corrente `b810f87ac8e50b16da908ce3f3741c1ee4d0206c`. Prossimo: collegare routine, pasti/storage, viaggio, socialità, turni, reddito, save/load e obiettivi leggibili; bisogni e denaro non punitivi.
| P1-006 | UX e onboarding | **Parziale ma ampliata e verificata:** HUD espone attività consigliate e blocchi di risorse/luogo, guida giornaliera facoltativa, registro event-backed delle interazioni residenti e feedback storage localizzato con capacità residua. Godot #213 Linux smoke, Windows export e Android arm64 APK PASS sullo SHA `b810f87ac8e50b16da908ce3f3741c1ee4d0206c`. Restano tutorial iniziale, obiettivi liberi, accessibilità, feedback completo per bisogni senza risorse, controlli touch/desktop e percorso save/load senza debug menu.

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
