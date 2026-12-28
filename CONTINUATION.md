# CONTINUATION — LIFE SIMULATION WORLD

## Punto di ripresa

Questa nota è stata aggiornata al checkpoint API18 del 28 dicembre 2026. Verificare sempre live HEAD e workflow exact-SHA prima di estendere le dichiarazioni di prova.

- Repository: progliodario/game-design-masterplan, branch main-only, direct commits, zero PR aperte al checkpoint.
- Checkpoint codice gameplay API18: `d2f050e1c9dde20b0f668fe6efdee0f1a5bc6852`; checkpoint repository verificato: `2a21e66d7c793db8eee61ce507d40676fe90a629`.
- Full reference matrix #697: 591 test/10 job PASS (Ubuntu 591; Windows 590 + uno skip intenzionale), Fast #313 e CodeQL #746 PASS sul medesimo SHA `2a21e66d7c793db8eee61ce507d40676fe90a629`.
- Godot #171 sul gameplay SHA `d2f050e1c9dde20b0f668fe6efdee0f1a5bc6852`: Linux headless gameplay/save-load/SimulationBridge smoke PASS, incluso API18 multi-container storage, accesso remoto rifiutato, pasti e clock HUD; Windows x86_64 packaged export/sidecar PASS. Android APK e CPython Android #127 erano ancora in esecuzione all'ultima riconciliazione.
- API18 integra zaino, dispensa e armadio domestici, locker Market, lista contenitori per edificio, trasferimenti singoli/bulk, peso/capacità e pasti kernel-backed. Il pannello sociale player→Luca API17 resta kernel-backed. Non è ancora una vertical slice; acceptance fisica Android/Windows e profiling restano aperti.

## Direzione aggiornata

La release 1.0 deve essere regionale, non un singolo quartiere: più quartieri collegati, nucleo urbano, aree residenziali/periferiche e spazio naturale/rurale raggiungibile, percorsi di vita giocabili, società persistente, economia, mobilità in due modalità, conseguenze e persistenza qualificata. Q01–Q40 restano baseline; ogni esclusione viene tracciata. Non fissare km²/population/occupations count prima di profiling. Vedi PROJECT_COMPASS.md, ROADMAP_TO_COMPLETION.md e DEC-053.

## Primo task non bloccato

Riprendere dal P1 di produzione:
1. **Prossimo outcome: una giornata coerente e giocabile** che colleghi routine domestica, pasti/storage, bisogni, viaggio, dialogo sociale, lavoro/Market, reddito, clock/HUD e save/load, con feedback/onboarding chiari.
2. Generalizzare il dialogo kernel-backed da Luca agli altri NPC, con opzioni contestuali, memorie e conseguenze direzionali.
3. Ampliare lo storage oltre il primo percorso: più categorie prodotto, feedback errori/permessi/capacità, round-trip save/load e idempotenza/no-duplicazione.

Poi chiudere recovery/fault injection SaveStore envelope v2 e persistenza appearance/oggetti prima di espandere la mappa. La vertical slice resta Gate 3; la regione 1.0 arriva dopo.

## Metodo

DEC-038 elimina approvazioni interne; DEC-046 mantiene il gioco reale come priorità (almeno 70% fino alla slice); DEC-044 impone test proporzionati al rischio. Non spendere denaro. Non ampliare Python reference senza blocco gameplay. Dopo un batch Godot eseguire import/build/smoke pertinenti; dopo modifiche kernel/persistenza ad alto rischio eseguire test mirati e matrice completa al gate. Aggiornare stato, backlog e handoff soltanto quando cambiano fatti o priorità; generare SESSION_START con lo script, non scriverlo a mano.

## Nuova sessione e handoff riutilizzabile

Per iniziare una nuova chat leggere SESSION_START.md, PROJECT_COMPASS.md, AGENTS.md e project-state.json, quindi verificare live HEAD e workflow exact-SHA. Il prompt riutilizzabile è NEW_CHAT_PROMPT.md. La repository è la memoria durevole: non ricostruire il progetto da chat history o conversazioni precedenti. Ogni modifica va committata direttamente su main con expected SHA, senza force push.
