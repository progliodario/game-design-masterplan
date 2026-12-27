# CONTINUATION — LIFE SIMULATION WORLD

## Punto di ripresa

Questa nota registra la baseline verificata prima del batch documentale del 27 dicembre 2026. All'inizio della prossima sessione riconciliare il vero HEAD live: il commit della revisione qui descritta avrà uno SHA successivo, quindi i run riportati sotto non certificano automaticamente quel nuovo commit.

- Repository: progliodario/game-design-masterplan, branch main-only, direct commits, zero PR aperte al checkpoint.
- HEAD prima della revisione documentale: fd636ba23972f860120c58436176ca7ae4b5a8b2.
- Fast #289 e CodeQL #722 PASS sullo SHA fd636ba23972f860120c58436176ca7ae4b5a8b2.
- Full reference matrix #676: 585 test/10 job PASS; CodeQL #719 PASS sul precedente SHA df99985db4d8ee2d5373ed409b05fb7885dd0e65.
- Godot #163 e CPython Android #118 PASS sul gameplay SHA 0c392a0e78bcbdd23e2452947acbc1ed5952adb7: Linux gameplay/save-load/bridge smoke, Windows packaged development export/sidecar lifecycle e Android arm64 AAR/APK export. Nessuna acceptance fisica è implicata.
- Il prototipo integra player Person/kernel needs/presence, wallet/Market, WorkTask/payroll, inventario/dispensa single/bulk, pasti da dispensa e il nuovo pannello player-selected player→Luca con read_social_context API17 e relazioni direzionali lette dal kernel. Il nuovo smoke e i test estesi sono in attesa di CI exact-SHA; non è una vertical slice.

## Direzione aggiornata

La release 1.0 deve essere regionale, non un singolo quartiere: più quartieri collegati, nucleo urbano, aree residenziali/periferiche e spazio naturale/rurale raggiungibile, percorsi di vita giocabili, società persistente, economia, mobilità in due modalità, conseguenze e persistenza qualificata. Q01–Q40 restano baseline; ogni esclusione viene tracciata. Non fissare km²/population/occupations count prima di profiling. Vedi PROJECT_COMPASS.md, ROADMAP_TO_COMPLETION.md e DEC-053.

## Primo task non bloccato

Riprendere dal P1 di produzione:
1. Completare e verificare il batch API17 del dialogo Luca (pannello selezionabile, read model direzionale, refusal/outcome, smoke), poi generalizzarlo a più NPC.
2. Inventario/storage: percorsi multi-prodotto e multi-container, quantità, peso/capacità, permessi, error feedback, round-trip e idempotenza.
3. Giornata coerente: attività domestiche, socialità, spostamento, turno, Market, consumo e clock; feedback/onboarding su desktop e touch.

Poi chiudere recovery/fault injection SaveStore envelope v2 e persistenza appearance/oggetti prima di espandere la mappa. La vertical slice resta Gate 3; la regione 1.0 arriva dopo.

## Metodo

DEC-038 elimina approvazioni interne; DEC-046 mantiene il gioco reale come priorità (almeno 70% fino alla slice); DEC-044 impone test proporzionati al rischio. Non spendere denaro. Non ampliare Python reference senza blocco gameplay. Dopo un batch Godot eseguire import/build/smoke pertinenti; dopo modifiche kernel/persistenza ad alto rischio eseguire test mirati e matrice completa al gate. Aggiornare stato, backlog e handoff soltanto quando cambiano fatti o priorità; generare SESSION_START con lo script, non scriverlo a mano.

## Nuova sessione e handoff riutilizzabile

Per iniziare una nuova chat leggere SESSION_START.md, PROJECT_COMPASS.md, AGENTS.md e project-state.json, quindi verificare live HEAD e workflow exact-SHA. Il prompt riutilizzabile è NEW_CHAT_PROMPT.md. La repository è la memoria durevole: non ricostruire il progetto da chat history o conversazioni precedenti. Ogni modifica va committata direttamente su main con expected SHA, senza force push.
