# CONTINUATION — LIFE SIMULATION WORLD

## Punto di ripresa

Questa nota è aggiornata al checkpoint HUD activity blockers del 28 dicembre 2026. Verificare sempre live HEAD e workflow exact-SHA prima di estendere le dichiarazioni di prova.

- Repository: progliodario/game-design-masterplan, branch main-only, direct commits, zero PR aperte al checkpoint.
- HEAD `main`: `ca61331ea2c9122e218baf5da60ff26f0a7f73bf`; un solo branch `main`, zero PR aperte.
- Full reference matrix #717 (593 test/10 job) e CodeQL #779: PASS sullo stesso SHA `63bbec95999eebf1a15fa533e85a864eebbd54a0`. Fast #349 e CodeQL #782: PASS sullo SHA `ca61331ea2c9122e218baf5da60ff26f0a7f73bf`.
- Godot #196 sullo stesso SHA: Linux headless gameplay smoke e Windows x86_64 packaged export PASS; Android arm64 APK in attesa dell'AAR CPython #154 sullo stesso SHA.
- API18 storage multi-contenitore e API19 attività temporizzate kernel-owned sono integrate. La HUD mostra ora i requisiti bloccanti del piano attività in un riquadro separato, senza ingrandire il pannello principale; Godot #196 verifica il requisito `not_at_home` e il ritorno a casa. Acceptance fisica Android/Windows e profiling restano aperti. Non è ancora una vertical slice.

## Direzione aggiornata

La release 1.0 deve essere regionale, non un singolo quartiere: più quartieri collegati, nucleo urbano, aree residenziali/periferiche e spazio naturale/rurale raggiungibile, percorsi di vita giocabili, società persistente, economia, mobilità in due modalità, conseguenze e persistenza qualificata. Q01–Q40 restano baseline; ogni esclusione viene tracciata. Non fissare km²/population/occupations count prima di profiling. Vedi PROJECT_COMPASS.md, ROADMAP_TO_COMPLETION.md e DEC-053.

## Primo task non bloccato

Riprendere dal P1 di produzione:
1. **Prossimo outcome: una giornata coerente e giocabile** che colleghi suggerimenti kernel-backed, routine domestica, pasti/storage, bisogni, viaggio, dialogo sociale, lavoro/Market, reddito, clock/HUD e save/load, con obiettivi e feedback leggibili.
2. Generalizzare il dialogo kernel-backed da Luca agli altri NPC e ampliare storage a più categorie, feedback errori e persistenza senza duplicazioni.
3. Attendere la conclusione dell'AAR CPython #154 e dell'APK Godot #196 sullo stesso SHA; poi pianificare acceptance su emulatore/dispositivo Android e Windows, install/upgrade e profiling reale.

Poi chiudere recovery/fault injection SaveStore envelope v2 e persistenza appearance/oggetti prima di espandere la mappa. La vertical slice resta Gate 3; la regione 1.0 arriva dopo.

## Metodo

DEC-038 elimina approvazioni interne; DEC-046 mantiene il gioco reale come priorità (almeno 70% fino alla slice); DEC-044 impone test proporzionati al rischio. Non spendere denaro. Non ampliare Python reference senza blocco gameplay. Dopo un batch Godot eseguire import/build/smoke pertinenti; dopo modifiche kernel/persistenza ad alto rischio eseguire test mirati e matrice completa al gate. Aggiornare stato, backlog e handoff soltanto quando cambiano fatti o priorità; generare SESSION_START con lo script, non scriverlo a mano.

## Nuova sessione e handoff riutilizzabile

Per iniziare una nuova chat leggere SESSION_START.md, PROJECT_COMPASS.md, AGENTS.md e project-state.json, quindi verificare live HEAD e workflow exact-SHA. Il prompt riutilizzabile è NEW_CHAT_PROMPT.md. La repository è la memoria durevole: non ricostruire il progetto da chat history o conversazioni precedenti. Ogni modifica va committata direttamente su main con expected SHA, senza force push.
