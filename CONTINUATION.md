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

- HEAD main: 0c27720ae58099f250400fa07a403a51d2bba09b; unico branch, nessuna PR aperta.
- DEC-045 è VERIFIED: CI #635 e CodeQL #465 hanno successo sullo SHA esatto 0c27720ae58099f250400fa07a403a51d2bba09b.
- Matrice completa: 566 test su 10 job CPython 3.11–3.15 × Ubuntu/Windows; Ubuntu 566 pass, Windows 565 pass + 1 skip intenzionale per filesystem case-insensitive.
- Fast targeted validation #32: 27 script tests e 501 kernel tests passati su Ubuntu e Windows; snapshot, integrity e demo passati.
- SaveStore harness eseguito su volumi temporanei CI: Ubuntu 43 pass; Windows 42 pass + 1 skip intenzionale. È evidenza di test di processo su runner, non qualifica power-loss o dispositivi fisici.
- Prossimo task non bloccato: Phase 2 engine feasibility. Esaminare docs/34 e docs/73, toolchain/licenze ufficiali, profili generici Windows/Android e formulare una selezione provvisoria senza inventare benchmark hardware.
