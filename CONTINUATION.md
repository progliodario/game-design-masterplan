# CONTINUATION — handoff operativo LIFE SIMULATION WORLD

> Leggere questo file soltanto se `SESSION_START.md`, `AGENTS.md`, `project-state.json` e `ROADMAP_TO_COMPLETION.md` non bastano a chiarire il passaggio di consegne. Le conversazioni precedenti sono contesto secondario: la repository è la memoria durevole. La politica attuale prevede di lavorare direttamente su main, con commit direttamente su `main`.

## Stato operativo sintetico

- La roadmap canonica da seguire fino alla release 1.0 è [ROADMAP_TO_COMPLETION.md](ROADMAP_TO_COMPLETION.md).
- Lo stato strutturato, i gate attivi e il prossimo task sono in [project-state.json](project-state.json); la fotografia iniziale è [SESSION_START.md](SESSION_START.md).
- Le regole permanenti sono in [AGENTS.md](AGENTS.md), il prompt riutilizzabile è [NEW_CHAT_PROMPT.md](NEW_CHAT_PROMPT.md).
- Il prototipo Python è un reference kernel engine-independent, non il gioco 3D e non una build di piattaforma.
- Motore OPEN fino alla valutazione tecnica; piattaforme Windows/Android; single-player first; budget €0; branch main-only. DEC-038 delega all'agente tutte le decisioni interne; DEC-040 fissa il primo dominio NPC workplace-attendance.

## Ripresa senza ricostruire il passato

1. Eseguire le verifiche GitHub live richieste da `AGENTS.md`.
2. Seguire la prima fase/gate non completata e non bloccata in `ROADMAP_TO_COMPLETION.md`.
3. Per il task scelto consultare solo backlog, decisioni, requisiti, specifiche, codice e test pertinenti.
4. Completare implementazione, regressioni, documentazione, revisione, commit e verifica CI/CodeQL sullo SHA esatto.
5. Aggiornare lo stato e lasciare il successivo task non bloccato.

## Stato verificato e prossimo task — 2026-12-24

- HEAD main prima del presente commit: e753223be28ae44cc7761a357db7a7a81bac9169; unico branch main, nessuna PR aperta.
- Baseline reference verificata: 566 test; CI #635 e CodeQL #465 sullo SHA esatto 0c27720ae58099f250400fa07a403a51d2bba09b. Non serve ripetere la matrice per questa modifica documentale/policy.
- DEC-046 è APPROVED: production-first permanente, target 70% effort sul gioco reale finché non esiste la vertical slice; reference Python in maintenance/support salvo blocchi gameplay dimostrati.
- Roadmap e backlog ora mettono prima scelta engine provvisoria, progetto engine reale, quartiere giocabile, controller/camera/interazione/NPC e save/load.
- Prossimo task: valutare ufficialmente Unreal vs Godot con documentazione/toolchain/licenze Windows+Android, prendere una decisione provvisoria reversibile sotto DEC-038 e iniziare immediatamente il bootstrap del progetto di produzione. Non attendere benchmark fisici per scrivere il primo gameplay.
- Verifica di questo commit: snapshot freshness + repository integrity; nessuna suite Python runtime completa richiesta perché non sono cambiati codice runtime o test. La CI push-time farà il controllo rapido.
