# CONTINUATION — LIFE SIMULATION WORLD

 > Handoff breve e sostituibile, non cronologia. La repository è la memoria durevole; non affidarti alla cronologia della chat o a conversazioni precedenti. Verificare sempre GitHub live e committare direttamente su main.

**Avvio nuova chat:** leggere `SESSION_START.md`, `PROJECT_COMPASS.md`, `AGENTS.md`, `project-state.json`; controllare HEAD e workflow live; poi seguire questo file e la roadmap. Prompt evergreen: `NEW_CHAT_PROMPT.md`.

## Direzione invariabile

Costruire il simulatore di vita 3D open world descritto in `PROJECT_COMPASS.md`. La vertical slice è un gate intermedio, non il prodotto finale. Release 1.0 resta il traguardo; non ridurre la visione.

## Stato verificato al checkpoint

- Repository: `progliodario/game-design-masterplan`, branch `main`; Live HEAD: `b7373562786af60305099eed16091029f8d07fb4`. Godot/Android gameplay evidence is now exact-SHA on this HEAD; full reference matrix #669 is on predecessor `6ec75711a188797708f0aa0e743db590a78d4b68`.
- Motore: Godot 4.8 Standard/GDScript provvisorio (DEC-047); Windows + Android; single-player/offline first; budget €0; decisioni tecniche interne delegate, nessuna richiesta di approvazione.
- Prototipo: distretto/casa, player humanoid/camera/movement/touch, HUD, clock/day-night, interazioni e Luca con schedule/route kernel-backed.
- Protagonista: Person kernel persistente distinta `player-protagonist`, presence, needs/energy, wallet/ledger, inventario, Market multi-prodotto e WorkTask API revision 15. Il Market espone catalogo dinamico (generi alimentari, acqua, mela e kit riparazione), acquisto/consumo kernel-authoritative, contratto assistente, turno 60 minuti, avanzamento, pausa/ripresa, submission e payroll exactly-once.
- **Godot #141** [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51935187928) sullo SHA `b7373562786af60305099eed16091029f8d07fb4`: Linux headless gameplay smoke, Windows x86_64 development export e Android arm64 debug APK export tutti pass. Lo smoke verifica acquisto/consumo multi-prodotto, saldo, inventario, bisogni e WorkTask/save-load.
- **CPython Android #96** [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51935187807) sullo stesso SHA: runtime CPython Android/AAR completato con successo.
- **Fast #258** [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51935187834) e **CodeQL #691** [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51935187811) sullo SHA `b7373562786af60305099eed16091029f8d07fb4`.
- Reference suite: inventario 585 (520 kernel/bridge/domain, 43 SaveStore, 22 scenari). Full matrix #669 [pass](https://github.com/progliodario/game-design-masterplan/actions/runs/51934967724) su SHA `6ec75711a188797708f0aa0e743db590a78d4b68` (585 test, 10 job). È un predecessore del HEAD live; la matrice completa deve essere ripetuta sul nuovo gate prima della release. Fast #258 e CodeQL #691 sono invece sul HEAD b737.
- SaveStore envelope v2: kernel world e presentation state (posizione/orientamento player e stato porta) sono nello stesso record atomico/checksummed; lettura legacy v1 e migrazione host sono mantenute. Non dichiarare ancora qualificata la recovery su crash reali o la persistenza completa di appearance/trasformazioni di tutti gli oggetti.

- Android device acceptance, Windows GUI playtest, install/upgrade, performance/termiche, rendering e audio restano non provati su hardware fisico.

## Prossimo task — ordine

1. Integrare inventario personale fuori dal Market: pannello sempre accessibile, peso/capacità, quantità e feedback di errori, senza duplicare i dati kernel.
2. Esporre i container domestici già presenti nel kernel attraverso read model e comandi idempotenti `store_product` / `take_product`; aggiungere accesso contestuale alla dispensa di casa e verificare ownership, permessi, capacità e round-trip.
3. Collegare interazioni domestiche (letto, doccia, cucina/divano) a comandi kernel e aggiornare bisogni/energia con esiti leggibili.
4. Integrare social interaction player↔Luca con scelte contestuali e relazioni persistenti, usando i comandi e read model kernel esistenti.
5. Ampliare presence e interni oltre i route-node starter, poi integrare una giornata giocabile completa.
6. Ripetere matrice completa 585+ test sul nuovo SHA, aggiornare snapshot/state e qualificare build/device separatamente.

## Vincoli e metodo

Non duplicare la simulazione di dominio in GDScript. Non confondere build AAR, export APK, avvio su dispositivo, test funzionali e profiling. Nessuna prova fisica inventata. Per cambi localizzati: test mirati e smoke target; matrice completa solo per modifiche kernel ad alto rischio/gate/release. Committare direttamente su main con expected SHA, niente PR, e verificare ogni run sullo SHA esatto. Aggiornare `project-state.json`, questo handoff, roadmap/backlog e rigenerare `SESSION_START.md` con `python scripts/project_snapshot.py --write`.

## Limite tecnico da non nascondere

SaveStore envelope v2 ha unificato kernel world e presentation state in un solo record checksummed e atomico; il vecchio formato host v1 è importato con migrazione controllata. Restano da qualificare fault-injection/crash recovery end-to-end sul nuovo flusso e da estendere la copertura di trasformazioni/appearance: non confondere test CI del file con prova di power-loss o acceptance su hardware fisico.
