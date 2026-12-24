# CONTINUATION — handoff operativo LIFE SIMULATION WORLD

> Handoff breve. La repository è la memoria durevole; verificare sempre GitHub live prima di scrivere. Seguire `AGENTS.md` e `ROADMAP_TO_COMPLETION.md`.

## Stato verificato al 2026-12-24

- Repository: [progliodario/game-design-masterplan](https://github.com/progliodario/game-design-masterplan), branch `main` soltanto; nessuna PR aperta.
- Baseline live prima di questo aggiornamento: `f9d9ae3f3a55953f42b07b92cd59ff31ad045889`.
- Fast targeted validation [#38](https://github.com/progliodario/game-design-masterplan/actions/runs/51499825814): **success**, entrambi i job Ubuntu e Windows superati sullo SHA esatto `f9d9ae3f3a55953f42b07b92cd59ff31ad045889`.
- CodeQL [#471](https://github.com/progliodario/game-design-masterplan/actions/runs/51499825871): **success**, job Python e GitHub Actions superati sullo stesso SHA. Il completamento dell'analisi non prova che gli alert siano assenti o già triagiati.
- Ultima matrice reference completa: 566 test, CI #635; Ubuntu 566 passati, Windows 565 passati + 1 skip intenzionale per filesystem case-insensitive. CI #635 e CodeQL #465 sono sullo SHA `0c27720ae58099f250400fa07a403a51d2bba09b`, non sul baseline live più recente.
- DEC-046 è APPROVED: produzione-first, target almeno 70% dello sforzo ingegneristico sul gioco reale finché non esiste la vertical slice. Python reference in maintenance/support; niente espansioni senza un blocco gameplay concreto.
- Motore ancora OPEN; Unreal Engine 5.9 è soltanto candidato PROPOSED. Windows e Android, single-player first, budget €0, nessuna dipendenza a pagamento.

## Prossimo lavoro non bloccato — iniziare il gioco reale

1. Confrontare rapidamente Unreal Engine 5.x e Godot 4.x con fonti ufficiali aggiornate: licenze, toolchain Windows/Android, maturità 3D, workflow e costo.
2. Prendere autonomamente una decisione PROVISIONAL e reversibile sotto DEC-038; registrare motivazioni, assunzioni e condizioni di revisione. Non aspettare benchmark fisici per iniziare.
3. Creare il progetto engine reale e un bootstrap riproducibile, quindi un blockout 3D compatto.
4. Nel primo batch gameplay implementare personaggio controllabile, input, camera terza persona, movimento e collisioni; aggiungere subito dopo interazione, HUD, un NPC navigabile e save/load minimo.
5. Integrare SimulationBridge senza duplicare nel motore le regole già presenti nel reference kernel.

## Regole di esecuzione

- Autonomia completa per tutte le decisioni interne; lavorare direttamente su `main` con expected-SHA protection.
- Raggruppare funzionalità compatibili in batch coerenti. Misurare il progresso in funzionalità realmente giocabili e build riproducibili.
- Test proporzionati al rischio: snapshot/integrity per docs, test mirati per codice localizzato, build + smoke gameplay per batch engine; matrice reference completa solo per cambi reference ad alto rischio, gate significativi e release.
- Non dichiarare esistente il progetto engine, una scena giocabile, una build o una vertical slice finché non sono stati creati e verificati davvero.
- Non inventare compatibilità, FPS, benchmark, prove fisiche o test superati. Se manca un device, lasciare aperta solo la qualifica che richiede quel device e continuare il lavoro indipendente.
- Dopo il prossimo commit, controllare che Fast targeted validation e CodeQL terminino sullo SHA esatto del nuovo HEAD.

