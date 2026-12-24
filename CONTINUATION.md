# CONTINUATION — LIFE SIMULATION WORLD

> Handoff breve. La repository è la memoria durevole; verificare sempre GitHub live, seguire AGENTS.md e ROADMAP_TO_COMPLETION.md.

La repository è l'unica memoria durevole: non affidarti alla cronologia della chat o alle conversazioni precedenti per ricostruire lo stato del progetto.

> Nuova chat: partire da `SESSION_START.md`, `AGENTS.md` e `project-state.json`; usare `NEW_CHAT_PROMPT.md` come prompt evergreen per il contesto completo.

## Stato al 2026-12-24

> Godot workflow #12: **SUCCESS** sullo SHA `9733c46f1e31bf22674be999f2b59bb28d304d62`. Smoke Linux e Windows, GDScript TCP client ↔ Python sidecar, SaveStore round-trip, export Windows x86_64, avvio headless e upload artifact sono passati. [Run #12](https://github.com/progliodario/game-design-masterplan/actions/runs/51580876774).



- Repository progliodario/game-design-masterplan, branch unico main; HEAD verificato `6fd953ea104ee7aec66191249c6be04d3f5e0c0e`, nessuna PR aperta.
- DEC-046: produzione-first, batching ampio, Python reference in maintenance/support; non aggiungere sistemi reference-only.
- DEC-047: Godot 4.8-stable Standard/GDScript PROVISIONALLY SELECTED sotto DEC-038. Decisione reversibile, non una qualification finale né un claim di performance.
- Progetto reale in production/godot/: distretto procedurale, player/camera/collisioni, porta, NPC waypoint, HUD/pausa, save/load prototipo e oggetti domestici interattivi (divano, cucina, letto).
- Workflow .github/workflows/godot-game-smoke.yml: import e gameplay smoke Linux/Windows, export Windows Desktop x86_64, avvio headless dell'eseguibile, checksum nel BUILD-INFO e artifact ZIP.
- Build Windows debug verificata: artifact `LIFE-SIMULATION-WORLD-Windows-x86_64-debug`, 34,842,500 byte, ID `17763344437`, scadenza 2027-01-07. Run #7: https://github.com/progliodario/game-design-masterplan/actions/runs/51578173690.
- Il salvataggio JSON e la routine NPC sono scaffolding; il sidecar Python loopback esiste come trasporto prototipo ma il client Godot/process lifecycle e il SaveStore kernel-owned restano OPEN.
- Fast targeted #50 e CodeQL #483 sono entrambi verdi sullo stesso SHA 6fd953e.
- Budget €0; Windows e Android; single-player first; nessuna dipendenza a pagamento.

## Prossimo task non bloccato

1. Specificare e implementare un trasporto locale limitato tra Godot e SimulationBridge v1.13/SimulationPersistence, iniziando da un sidecar Windows; preservare ID dominio stabili, DTO detached e idempotenza comandi.
2. Sostituire NPC waypoint e save JSON con read model/person/nearby/activity e SaveStore kernel-owned; smoke end-to-end sul Windows build.
3. Preparare export Android debug APK con template ufficiali e SDK; eseguire install/start smoke su emulator quando supportato.
4. Manual playtest Windows quando disponibile un desktop interattivo; rifinire camera, movimento, collisioni e UX.
5. Espandere la vertical slice con bisogni, routine, social/work/economia, tempo autorevole, animazioni/audio.

## Regole

Ogni modifica va committata direttamente su main con expected SHA; nessun branch o PR.
- Commit diretto su main con expected SHA; nessun branch/PR.
- Raggruppare funzionalità compatibili per commit; progressi misurati in gameplay lanciabile, non in conteggi di test.
- Test focalizzati: Godot headless import + smoke per batch produzione; full reference matrix soltanto per cambi reference ad alto rischio/gate/release.
- Non dichiarare una scena o un controller verificato senza aver lanciato davvero il progetto.
- Build Windows attuale: debug non firmata, smoke di processo headless superato; GUI manuale, installazione utente, Android e hardware restano non verificati.
- Non inventare FPS, performance, compatibilità, build o risultati device.
