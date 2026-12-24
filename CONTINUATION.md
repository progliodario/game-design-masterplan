# CONTINUATION — LIFE SIMULATION WORLD

> Handoff breve. La repository è la memoria durevole; verificare sempre GitHub live, seguire AGENTS.md e ROADMAP_TO_COMPLETION.md.

La repository è l'unica memoria durevole: non affidarti alla cronologia della chat o alle conversazioni precedenti per ricostruire lo stato del progetto.

> Nuova chat: partire da `SESSION_START.md`, `AGENTS.md` e `project-state.json`; usare `NEW_CHAT_PROMPT.md` come prompt evergreen per il contesto completo.

## Stato al 2026-12-24

> Godot smoke #3: **SUCCESS** sullo SHA `0b49f5365cc780d6efe5f82fbc0822161cf406e0` (run [#3](https://github.com/progliodario/game-design-masterplan/actions/runs/51503898575)). Import, bootstrap giocatore/NPC/porta/HUD, interazione porta e save/load round-trip sono passati.

> Le prime due esecuzioni hanno trovato errori nel metodo viewport, nel tipo dell'array NPC e nella validazione numerica JSON; tutti sono stati corretti prima del run #3.

- Repository progliodario/game-design-masterplan, branch unico main; prima del presente batch HEAD 0eb3e7adc27e519a713fb8224a8faf907eb5d823, nessuna PR aperta.
- DEC-046: produzione-first, batching ampio, Python reference in maintenance/support; non aggiungere sistemi reference-only.
- DEC-047: Godot 4.8-stable Standard/GDScript PROVISIONALLY SELECTED sotto DEC-038. Decisione reversibile, non una qualification finale né un claim di performance.
- Progetto reale aggiunto in production/godot/: distretto procedurale, CharacterBody3D player/controller, camera third-person, collisioni, sprint/salto, porta interagibile, NPC waypoint con dialogo, HUD/pausa, save/load JSON locale versionato.
- Workflow .github/workflows/godot-game-smoke.yml aggiunto: scarica il motore ufficiale Godot 4.8 e lancia import headless e smoke di interazione/round-trip.
- Lo smoke headless Godot è passato sullo SHA `0b49f53`; la build Windows/Android e la prova manuale su dispositivi restano da realizzare.
- Il salvataggio JSON e la routine NPC sono scaffolding; SimulationBridge adapter e SaveStore kernel-owned restano OPEN.
- La CI Python preesistente sul precedente SHA 0eb3e7a era rossa solo perché SESSION_START.md non era rigenerato dopo modifiche allo stato; il batch rigenera lo snapshot dal project-state.json. CodeQL #472 era verde sullo SHA precedente.
- Budget €0; Windows e Android; single-player first; nessuna dipendenza a pagamento.

## Prossimo task non bloccato

1. Creare un preset di esportazione Windows e un workflow CI che produca una development build riproducibile.
2. Avviare la build Windows, verificarla manualmente e rifinire controller/camera/collisioni.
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
