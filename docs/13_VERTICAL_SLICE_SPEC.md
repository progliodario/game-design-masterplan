# Vertical Slice Specification / Specifica della vertical slice

**Status:** APPROVED INTERMEDIATE MILESTONE — prima prova integrata del prodotto; non è il gioco finale e non limita la release 1.0.  
**Purpose:** dimostrare una giornata di vita giocabile in un quartiere compatto prima dell'espansione regionale.

## 1. Domanda di prodotto

Il giocatore può entrare in un quartiere moderno, scegliere come trascorrere una giornata, incontrare persone persistenti, svolgere attività significative, prendere decisioni con conseguenze, salvare, uscire e rientrare trovando uno stato coerente? Il mondo continua a funzionare anche senza il giocatore?

La slice deve dimostrare l'integrazione di movimento, luoghi, NPC, lavoro, economia, relazioni, tempo, ambiente, mobilità e persistenza. Le esclusioni della slice sono temporanee: ogni omissione dalla release 1.0 richiederà una decisione esplicita e tracciata.

## 2. Confini

### Incluso
- Un quartiere originale compatto e denso, percorribile e leggibile.
- Spazi pubblici, residenze, negozi/servizi, workplace e interni con interazioni reali.
- Un protagonista personalizzabile per quanto previsto dal gate.
- NPC nominati persistenti e popolazione di sfondo a LOD più economico.
- Clock/day-night e un set limitato di meteo che cambia alcune attività.
- Walking e almeno una seconda modalità di mobilità completamente giocabile.
- Accessi pubblici/privati, inventario, contenitori e proprietà di base.
- Lavoro/task, compenso, acquisti, consumi e costi essenziali.
- Relazioni multidimensionali e dialoghi/scelte contestuali.
- Routine NPC e obiettivi autonomi.
- Più slot manuali, autosave, migrazione e recovery verificati.
- Build Windows e Android con input e profili qualità separati.

### Escluso dalla slice, non automaticamente dalla 1.0
- Intero paese/continente/pianeta e streaming regionale completo.
- Centinaia di professioni tutte simulate in profondità.
- Intero ciclo generazionale o ogni istituzione in profondità.
- Multiplayer, server persistenti o account cloud.
- Ogni classe di veicolo, interno e animazione.
- Garanzia 1080p/60 su hardware non profilato.

## 3. Composizione del distretto

- Blocco residenziale con accessi diversi.
- Strada commerciale con almeno due tipologie di servizio.
- Workplace con loop di attività e compenso.
- Piazza/luogo pubblico d'incontro.
- Connessione di trasporto o accesso a veicolo per il secondo modo di mobilità.
- Area esterna influenzata da orario/meteo.
- Interni con affordance, accesso e interazioni distinguibili.

Il luogo è fittizio. Non copiare indirizzi privati o dati di residenti reali.

## 4. Loop del giocatore

1. Creare/selezionare un personaggio.
2. Esplorare luoghi, persone e opportunità.
3. Scegliere liberamente un'attività (lavoro, socialità, acquisti, esplorazione, riposo o altro).
4. Il mondo valuta tempo, accessi, risorse, skill, relazioni e contesto.
5. Gli NPC proseguono le proprie routine e reagiscono agli eventi.
6. Denaro, inventario, relazioni, schedule e stato locale si aggiornano.
7. Salvare, uscire, ricaricare e verificare la continuità.

Non è necessaria una catena di quest obbligatoria. Il mondo deve esporre opportunità e conseguenze.

## 5. Quantità minime indicative della slice

| Elemento | Target di slice |
|---|---:|
| Distretto | 1, compatto e denso |
| Edifici accessibili | 8–12 |
| Interni significativi | 4–6 |
| NPC nominati e persistenti | 12–20 |
| Agenti di sfondo | 30–60, con LOD/aggregazione |
| Template lavoro/task | 3–5 |
| Famiglie di interazioni | 5–8 |
| Modalità di mobilità | 2 effettivamente giocabili |
| Stati meteo | 3 |
| Clock | giorno/notte |
| Salvataggi | 2 slot manuali + autosave |

Sono obiettivi di produzione da validare con profiling, non impegni di densità per 1.0. Ridurre temporaneamente una quantità se serve a mantenere un percorso integrato stabile, registrando la deviazione e il piano di chiusura.

## 6. Dimostrazioni obbligatorie

| Sistema | Prova richiesta |
|---|---|
| Movimento/camera | Traversal, collisioni, range interazione e camera stabili. |
| Streaming | Celle del distretto senza stalli visibili gravi e senza reset di stato. |
| Interni/accessi | Spazi pubblici, privati e riservati distinguibili e coerenti. |
| Identità NPC | NPC nominati restano gli stessi dopo uscita/riavvio. |
| Autonomia NPC | Schedule e reazioni ad alcune interruzioni significative. |
| Tempo/meteo | Clock indipendente dal frame rate; meteo influenza presentation e attività selezionate. |
| Lavoro/economia | Un task produce reddito; acquisto/spesa cambia il saldo kernel. |
| Relazioni | Scelte sociali influenzano almeno due dimensioni realmente lette dal kernel e persistono. |
| Conseguenze | Un'azione produce un cambiamento persistente sociale/economico/accesso. |
| Mobilità | Due modi diversi di spostamento sono controllabili e percorribili. |
| Save/load | Slot/autosave recuperano stato coerente e senza duplicazioni. |
| Input | Mouse/tastiera e touch invocano gli stessi outcome di gameplay. |

## 7. Stato attuale del prototipo

Il prototipo non è più un semplice loop host-side con bisogni e denaro locali. Sono già integrati:
- Person stabile del kernel per il protagonista e presence su route node validati;
- needs kernel-authoritative e HUD letto dal read model Person;
- wallet/ledger, Market, acquisto e consumo prodotti;
- WorkTask da 60 minuti, avanzamento/pausa/ripresa/submission e payroll exactly-once;
- inventario personale e dispensa domestica con trasferimenti singoli e bulk, access checks e quantità/peso/capacità nei percorsi esistenti;
- pasti che consumano provviste della dispensa quando non ci sono alimenti nello zaino;
- saluto player→Luca kernel-backed, con co-location e conseguenza sul bisogno sociale coperti dallo smoke.

La prova Godot #163 e CPython Android #118 è sullo SHA 0c392a0e78bcbdd23e2452947acbc1ed5952adb7: Linux headless gameplay/save-load/bridge smoke, Windows packaged export/sidecar lifecycle e APK Android arm64 export. Questo non prova acceptance fisica né una giornata completa. Scelte di dialogo, feedback relazionale, UX multi-container, integrazione della giornata, crash recovery e persistenza completa restano aperti.

## 8. Criteri di accettazione

La slice è accettata soltanto quando:
- una sessione completa è giocabile su Windows e Android senza debug tooling;
- i percorsi chiave e le due modalità di mobilità funzionano su entrambi i target;
- NPC e stato economico/sociale persistono uscendo e rientrando;
- save/load/recovery non perdono né duplicano entità, denaro o oggetti;
- non sono noti blocker critici riproducibili di progressione o corruzione;
- prestazioni, memoria e termiche sono misurate su hardware nominato;
- frame-time spike e caricamenti sono registrati, non mascherati dall'FPS medio;
- le feature differite e le esclusioni sono documentate.

## 9. Scenari di acceptance

**A — Giornata ordinaria:** casa → viaggio → lavoro → compenso → Market → acquisto/consumo → ritorno → salvataggio e reload.

**B — Continuità sociale:** incontro, scelta contestuale (incluso eventuale rifiuto), esito relazionale letto dal kernel, tempo che passa, uscita e rientro.

**C — Accessi e conseguenze:** tentativo di accesso a uno spazio privato/riservato; permesso, testimoni e conseguenze coerenti.

**D — Tempo e meteo:** stessa attività in condizioni diverse con feedback contestuale verificabile.

**E — Recovery:** salvataggio valido, interruzione simulata del successivo aggiornamento, ripristino dell'ultimo record valido senza perdita o duplicazione.

## 10. Deliverable

- Build Windows e Android identificabili per SHA.
- Scena benchmark e script di acceptance ripetibili.
- Inventario contenuti/edifici/NPC e matrice sistemi.
- Known issues, report prestazioni, report save/recovery.
- Esito acceptance umano sui target fisici disponibili e limiti dichiarati.

## 11. Regola di espansione

Non espandere il quartiere solo perché visivamente piacevole. Prima chiudere loop, persistenza, usabilità e profili prestazionali. Dopo la slice si procede ai quartieri/ambienti regionali definiti dalla roadmap; non si considera il quartiere un surrogato della 1.0.
