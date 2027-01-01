# CONTINUATION — LIFE SIMULATION WORLD

## Punto di ripresa — 1 gennaio 2027

- Repository: `progliodario/game-design-masterplan`; policy main-only, commit diretti su `main`, nessuna PR.
- HEAD live: `b810f87ac8e50b16da908ce3f3741c1ee4d0206c`; unico branch `main`; PR aperte: 0; issue aperte: 0.
- Godot #213: Linux headless gameplay/SimulationBridge/save-load smoke, Windows x86_64 development export e Android arm64 debug APK PASS sullo SHA corrente.
- CPython AAR #170: PASS sullo stesso SHA `b810f87ac8e50b16da908ce3f3741c1ee4d0206c`.
- Fast #378 e CodeQL #812: PASS sullo stesso SHA `b810f87ac8e50b16da908ce3f3741c1ee4d0206c`.
- Baseline congiunta full CI #724 + CodeQL #793: 593 test/10 job PASS sullo SHA `b7fafbc6660c3156a17c25177a3ea82a082479c3`. Matrice reference più recente #733: 593 test/10 job PASS su `099a741dbd82c8de94545ac4973b7ccf82fc2c64`, ma CodeQL #811 sullo stesso SHA è stato cancellato; #733 resta una prova CI separata.
- «Spunto per oggi» e dialogo/history event-backed Luca/Ada/Marta sono inclusi nello smoke di produzione #213; le regole restano nel kernel.
- Storage: selettore quantità e limiti coperti dallo smoke #213; la regressione host per retry dello stesso trasferimento dopo save/restore passa nella matrice #733 sullo SHA precedente. Restano categorie/unità più ampie e qualifica end-to-end nel gioco.
- Nessuna acceptance fisica Android/emulatore, Windows GUI, install/upgrade o misura prestazionale/termica/batteria è implicata da export/headless CI.

## Stato prodotto

Godot 4.8 è il prototipo di produzione per Windows/Android, single-player offline. Non è ancora una vertical slice. Non confondere export Android con runtime su device, export Windows con GUI acceptance o CI con profiling reale. Restano aperti l'accettazione su device/emulatore Android, Windows GUI, install/upgrade, misure prestazionali/termiche, e diagnosi dell'anomalia grafica Android a bande in mancanza di riproduzione e logcat.

La release 1.0 deve essere una regione coerente con più quartieri collegati, percorsi di vita giocabili, società/economia persistenti, mobilità in due modalità e salvataggi affidabili. Q01–Q40 restano baseline; ogni esclusione va tracciata. Non fissare km²/population/occupations count prima del profiling. Riferimenti: PROJECT_COMPASS.md, ROADMAP_TO_COMPLETION.md e DEC-053.

## Primo task non bloccato

1. **Completare il ciclo storage residuo:** categorie e unità più ampie, quantità selezionabili/chiare, trasferimenti cross-container, save/load round-trip senza duplicazione e retry idempotente. Il kernel resta autorità per quantità, accesso, capacità e conseguenze.
2. Integrare una giornata leggibile collegando clock, bisogni, guida giornaliera, routine casa, pasti/storage, travel, dialogo sociale, Market/WorkTask/payroll e save/load; obiettivi facoltativi e feedback non punitivi.
3. Approfondire il dialogo residenti: discovery data-driven e branching authored, distinguendo eventi registrati, conoscenza, inferenza e convinzioni; niente attribuzioni mentali implicite dal solo event history.
4. Qualificare SaveStore envelope v2 con fault injection, last-known-good recovery, multi-slot/autosave, force-stop/restart, migrazione e idempotenza dopo restore; persistere appearance e trasformazioni oggetti residue.

Poi chiudere la vertical slice ripetibile e soltanto dopo espandere la regione 1.0.

## Metodo

DEC-038 elimina approvazioni interne; DEC-046 mantiene il gioco reale come priorità (almeno 70% fino alla slice); DEC-044 impone test proporzionati al rischio. Non spendere denaro né introdurre dipendenze a pagamento. Non ampliare Python reference senza blocco gameplay. Dopo un batch Godot eseguire import/build/smoke pertinenti; dopo modifiche kernel/persistenza ad alto rischio eseguire test mirati e matrice completa al gate. Non scrivere prove non eseguite. Aggiornare stato, backlog e handoff quando cambiano fatti o priorità; generare SESSION_START con `python scripts/project_snapshot.py --write`.

## Nuova sessione e handoff riutilizzabile

Per iniziare una nuova chat leggere SESSION_START.md, PROJECT_COMPASS.md, AGENTS.md e project-state.json, quindi verificare live HEAD e workflow exact-SHA. Il prompt riutilizzabile è NEW_CHAT_PROMPT.md. La repository è la memoria durevole: non ricostruire il progetto da chat history. Ogni modifica va committata direttamente su main con expected SHA, senza force push.
