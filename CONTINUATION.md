# CONTINUATION — LIFE SIMULATION WORLD

## Punto di ripresa — 29 dicembre 2026

- Repository: `progliodario/game-design-masterplan`; policy main-only, commit diretti su `main`, nessuna PR.
- HEAD live: `8b7977e44411b0f90e5bf383b059696401791ab9`.
- Branch: solo `main`; PR aperte: 0.
- Fast #368 e CodeQL #802: PASS sullo SHA corrente.
- Godot #210: Linux headless gameplay smoke e Windows x86-64 packaged export PASS sullo SHA corrente.
- AAR CPython Android #167 è in corso; il job APK arm64 Godot #210 attende l'artefatto dello stesso SHA. Non dichiarare ancora l'export Android del commit corrente come PASS.
- Full reference matrix #724 (593 test/10 job) PASS sullo SHA separato `b7fafbc6660c3156a17c25177a3ea82a082479c3`; non è stata rilanciata sul current HEAD.
- La guida giornaliera facoltativa «Spunto per oggi» è verificata completamente in Linux/Windows/Android packaging da Godot #206 + AAR #163 sullo SHA `14bb838e4116eb45da1882374ebba47c8a665326`; lo smoke corrente #210 la re-esegue su Linux.
- Il roster social include Luca, Ada e Marta; il pannello registra azione/ora/esito solo per eventi in presenza con provenienza participant_event e partecipazione sia del protagonista sia del residente selezionato. Godot #210 Linux smoke passa.
- Storage UI: kg liberi, accesso localizzato, rifiuti kernel tradotti in istruzioni italiane. Smoke #210 Linux verifica sei casi e il fallback.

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
