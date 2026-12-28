# CONTINUATION — LIFE SIMULATION WORLD

## Punto di ripresa

Questa nota è stata aggiornata al checkpoint API18 del 28 dicembre 2026. Verificare sempre live HEAD e workflow exact-SHA prima di estendere le dichiarazioni di prova.

- Repository: progliodario/game-design-masterplan, branch main-only, direct commits, zero PR aperte al checkpoint.
- Checkpoint codice gameplay API18: `d2f050e1c9dde20b0f668fe6efdee0f1a5bc6852`; checkpoint repository verificato: `2a21e66d7c793db8eee61ce507d40676fe90a629`.
- Full reference matrix #699: 591 test/10 job PASS (Ubuntu 591; Windows 590 + uno skip intenzionale), Fast #316 e CodeQL #749 PASS sul medesimo SHA `cf943b598222ebc06fc5a022373a013553ec13d4`. API19 aggiunge due test kernel e porta il source inventory a 593; la matrice #710 da 593 test è PASS (Ubuntu 593; Windows 592 + uno skip intenzionale), insieme a Fast #329 e CodeQL #762 sullo SHA `f5c9ad4711e7843eb3a6d3e8e4fdf3749f344d0d`.
- Godot #171 sul gameplay SHA `d2f050e1c9dde20b0f668fe6efdee0f1a5bc6852`: tutti e tre i job PASS — Linux headless gameplay/save-load/SimulationBridge smoke, Windows x86_64 packaged export/sidecar e Android arm64 APK. CPython Android #127 ha superato l'AAR/runtime sullo stesso SHA.
- API18 integra storage multi-contenitore con permessi per edificio; API19 modella attività temporizzate kernel-owned e fa avanzare il clock per doccia, sonno, relax, consumo e lavoro. Godot #185 sullo SHA `51b3b64f13dcdca66d814dbb5e255d9de6174260` ha superato Linux headless timed-activity smoke, inclusa la verifica che il turno lavoro avanzi clock e WorkTask esattamente di 15 minuti, e Windows package. L'APK Android aspetta l'AAR CPython #143; acceptance fisica Android/Windows e profiling restano aperti. Non è ancora una vertical slice.

## Direzione aggiornata

La release 1.0 deve essere regionale, non un singolo quartiere: più quartieri collegati, nucleo urbano, aree residenziali/periferiche e spazio naturale/rurale raggiungibile, percorsi di vita giocabili, società persistente, economia, mobilità in due modalità, conseguenze e persistenza qualificata. Q01–Q40 restano baseline; ogni esclusione viene tracciata. Non fissare km²/population/occupations count prima di profiling. Vedi PROJECT_COMPASS.md, ROADMAP_TO_COMPLETION.md e DEC-053.

## Primo task non bloccato

Riprendere dal P1 di produzione:
1. **Prossimo outcome: una giornata coerente e giocabile** che colleghi routine domestica, pasti/storage, bisogni, viaggio, dialogo sociale, lavoro/Market, reddito, clock/HUD e save/load, con feedback/onboarding chiari.
2. Generalizzare il dialogo kernel-backed da Luca agli altri NPC e ampliare storage a più categorie, feedback errori e persistenza senza duplicazioni.
3. Completare Android APK/AAR API19, quindi pianificare acceptance su emulatore/dispositivo e profiling reale.

Poi chiudere recovery/fault injection SaveStore envelope v2 e persistenza appearance/oggetti prima di espandere la mappa. La vertical slice resta Gate 3; la regione 1.0 arriva dopo.

## Metodo

DEC-038 elimina approvazioni interne; DEC-046 mantiene il gioco reale come priorità (almeno 70% fino alla slice); DEC-044 impone test proporzionati al rischio. Non spendere denaro. Non ampliare Python reference senza blocco gameplay. Dopo un batch Godot eseguire import/build/smoke pertinenti; dopo modifiche kernel/persistenza ad alto rischio eseguire test mirati e matrice completa al gate. Aggiornare stato, backlog e handoff soltanto quando cambiano fatti o priorità; generare SESSION_START con lo script, non scriverlo a mano.

## Nuova sessione e handoff riutilizzabile

Per iniziare una nuova chat leggere SESSION_START.md, PROJECT_COMPASS.md, AGENTS.md e project-state.json, quindi verificare live HEAD e workflow exact-SHA. Il prompt riutilizzabile è NEW_CHAT_PROMPT.md. La repository è la memoria durevole: non ricostruire il progetto da chat history o conversazioni precedenti. Ogni modifica va committata direttamente su main con expected SHA, senza force push.
