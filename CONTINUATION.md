# CONTINUATION — LIFE SIMULATION WORLD

> Handoff breve. La repository è la memoria durevole; verificare sempre GitHub live, seguire AGENTS.md e ROADMAP_TO_COMPLETION.md.

La repository è l'unica memoria durevole: non affidarti alla cronologia della chat o alle conversazioni precedenti per ricostruire lo stato del progetto.

> Nuova chat: partire da `SESSION_START.md`, `AGENTS.md` e `project-state.json`; usare `NEW_CHAT_PROMPT.md` come prompt evergreen per il contesto completo.

## Stato al 2026-12-24

> Esito Godot smoke #2: run sullo SHA `34531b3` ha superato import/script compilation e bootstrap/porta; il round-trip è fallito perché `load_game()` ha restituito `false`. Il loader ora tratta schema version e waypoint come valori numerici interi JSON finiti e lo smoke mostrerà il messaggio HUD esatto in caso di ulteriore rifiuto. Il nuovo esito è pendente.

> Esito Godot smoke iniziale: run #1 sullo SHA `bdf922c` ha scaricato Godot 4.8 e completato lo scan editor, ma il gameplay smoke è fallito per `get_viewport_rect()` non disponibile su `CharacterBody3D` e per il passaggio di un `Array` non tipizzato all'API NPC `Array[Vector3]`. Le due correzioni sorgente sono incluse nel batch successivo; il nuovo esito è ancora pendente.

- Repository progliodario/game-design-masterplan, branch unico main; prima del presente batch HEAD 0eb3e7adc27e519a713fb8224a8faf907eb5d823, nessuna PR aperta.
- DEC-046: produzione-first, batching ampio, Python reference in maintenance/support; non aggiungere sistemi reference-only.
- DEC-047: Godot 4.8-stable Standard/GDScript PROVISIONALLY SELECTED sotto DEC-038. Decisione reversibile, non una qualification finale né un claim di performance.
- Progetto reale aggiunto in production/godot/: distretto procedurale, CharacterBody3D player/controller, camera third-person, collisioni, sprint/salto, porta interagibile, NPC waypoint con dialogo, HUD/pausa, save/load JSON locale versionato.
- Workflow .github/workflows/godot-game-smoke.yml aggiunto: scarica il motore ufficiale Godot 4.8 e lancia import headless e smoke di interazione/round-trip.
- Nessun esito Godot è ancora disponibile al momento del commit del batch; finché il workflow non termina sullo SHA esatto, build/runtime smoke restano UNVERIFIED.
- Il salvataggio JSON e la routine NPC sono scaffolding; SimulationBridge adapter e SaveStore kernel-owned restano OPEN.
- La CI Python preesistente sul precedente SHA 0eb3e7a era rossa solo perché SESSION_START.md non era rigenerato dopo modifiche allo stato; il batch rigenera lo snapshot dal project-state.json. CodeQL #472 era verde sullo SHA precedente.
- Budget €0; Windows e Android; single-player first; nessuna dipendenza a pagamento.

## Prossimo task non bloccato

1. Eseguire il workflow Godot su questo commit e correggere parser/runtime smoke finché verde.
2. Avviare il progetto su Windows e produrre una development build riproducibile.
3. Integrare SimulationBridge e SimulationPersistence nel progetto Godot senza duplicare regole autorevoli.
4. Sostituire NPC placeholder e save locale con stato kernel-backed; estendere la scena in una vertical slice.
5. Aggiungere export Android e test su hardware quando disponibili; misurare frame-time/memoria/termiche senza inferire risultati mancanti.

## Regole

Ogni modifica va committata direttamente su main con expected SHA; nessun branch o PR.
- Commit diretto su main con expected SHA; nessun branch/PR.
- Raggruppare funzionalità compatibili per commit; progressi misurati in gameplay lanciabile, non in conteggi di test.
- Test focalizzati: Godot headless import + smoke per batch produzione; full reference matrix soltanto per cambi reference ad alto rischio/gate/release.
- Non dichiarare una scena o un controller verificato senza aver lanciato davvero il progetto.
- Non inventare FPS, performance, compatibilità, build o risultati device.
