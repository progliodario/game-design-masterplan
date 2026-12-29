# CONTINUATION — LIFE SIMULATION WORLD

## Punto di ripresa

Questa nota è aggiornata al checkpoint HUD activity blockers del 28 dicembre 2026. Verificare sempre live HEAD e workflow exact-SHA prima di estendere le dichiarazioni di prova.

- Repository: progliodario/game-design-masterplan, branch main-only, direct commits, zero PR aperte al checkpoint.
- HEAD `main`: `9ebc2a1d9288b9bb09d87a54ddfa583ce9131c08`; un solo branch `main`, zero PR aperte.
- Fast #357 e CodeQL #791: PASS sullo stesso SHA `9ebc2a1d9288b9bb09d87a54ddfa583ce9131c08`.
- Godot #201 sullo stesso SHA: Linux headless e Windows packaged export/sidecar smoke PASS; Android arm64 APK attende AAR CPython #158 sullo stesso SHA.
- Il roster Godot ora include Luca, Ada e Marta dal kernel. Un controller NPC parametrico legge il Person e la posizione di ciascuno; il dialogo selezionato viene instradato al target attivo e smoke verifica i cambiamenti relazionali reali per tutti e tre. API18 storage e API19 attività temporizzate restano integrate.
- Full reference matrix #720 (593 test/10 job) resta l'ultima baseline reference sullo SHA `6483af57ceb1f70a213ee18c764d4080136828d1`. Acceptance fisica Android/Windows e profiling restano aperti. Non è ancora una vertical slice.

## Direzione aggiornata

La release 1.0 deve essere regionale, non un singolo quartiere: più quartieri collegati, nucleo urbano, aree residenziali/periferiche e spazio naturale/rurale raggiungibile, percorsi di vita giocabili, società persistente, economia, mobilità in due modalità, conseguenze e persistenza qualificata. Q01–Q40 restano baseline; ogni esclusione viene tracciata. Non fissare km²/population/occupations count prima di profiling. Vedi PROJECT_COMPASS.md, ROADMAP_TO_COMPLETION.md e DEC-053.

## Primo task non bloccato

Riprendere dal P1 di produzione:
1. **Prossimo outcome: una giornata coerente e giocabile** che colleghi suggerimenti kernel-backed, routine domestica, pasti/storage, bisogni, viaggio, dialogo sociale, lavoro/Market, reddito, clock/HUD e save/load, con obiettivi e feedback leggibili.
2. Generalizzare il dialogo kernel-backed da Luca agli altri NPC e ampliare storage a più categorie, feedback errori e persistenza senza duplicazioni.
3. Pianificare acceptance su emulatore/dispositivo Android e Windows, install/upgrade e profiling reale; il packaging multipiattaforma API19 è completato.

Poi chiudere recovery/fault injection SaveStore envelope v2 e persistenza appearance/oggetti prima di espandere la mappa. La vertical slice resta Gate 3; la regione 1.0 arriva dopo.

## Metodo

DEC-038 elimina approvazioni interne; DEC-046 mantiene il gioco reale come priorità (almeno 70% fino alla slice); DEC-044 impone test proporzionati al rischio. Non spendere denaro. Non ampliare Python reference senza blocco gameplay. Dopo un batch Godot eseguire import/build/smoke pertinenti; dopo modifiche kernel/persistenza ad alto rischio eseguire test mirati e matrice completa al gate. Aggiornare stato, backlog e handoff soltanto quando cambiano fatti o priorità; generare SESSION_START con lo script, non scriverlo a mano.

## Nuova sessione e handoff riutilizzabile

Per iniziare una nuova chat leggere SESSION_START.md, PROJECT_COMPASS.md, AGENTS.md e project-state.json, quindi verificare live HEAD e workflow exact-SHA. Il prompt riutilizzabile è NEW_CHAT_PROMPT.md. La repository è la memoria durevole: non ricostruire il progetto da chat history o conversazioni precedenti. Ogni modifica va committata direttamente su main con expected SHA, senza force push.
