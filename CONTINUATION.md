# CONTINUATION — LIFE SIMULATION WORLD

## Punto di ripresa

Questa nota è aggiornata al checkpoint HUD activity blockers del 28 dicembre 2026. Verificare sempre live HEAD e workflow exact-SHA prima di estendere le dichiarazioni di prova.

- Repository: progliodario/game-design-masterplan, branch main-only, direct commits, zero PR aperte al checkpoint.
- HEAD `main` al checkpoint documentale: `b7fafbc6660c3156a17c25177a3ea82a082479c3`; un solo branch `main`, zero PR aperte.
- Full matrix #724 (593 test/10 job), Fast #359 e CodeQL #793: PASS sullo stesso SHA `b7fafbc6660c3156a17c25177a3ea82a082479c3`.
- Godot #201 e CPython AAR #158: Linux headless, Windows packaged export/sidecar smoke e Android arm64 APK PASS sullo stesso gameplay SHA `9ebc2a1d9288b9bb09d87a54ddfa583ce9131c08`.
- Il roster Godot include Luca, Ada e Marta dal kernel. Il controller NPC parametrico instrada le scelte sociali al target attivo e smoke verifica cambiamenti relazionali reali per tutti e tre. API18 storage e API19 attività temporizzate restano integrate.
- Acceptance fisica Android/Windows e profiling restano aperti. Non è ancora una vertical slice.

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
