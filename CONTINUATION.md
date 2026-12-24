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

- HEAD main al momento della riconciliazione: d1c21587ec7a1c336e81a6f959c94579f761a085; unico branch, nessuna PR aperta.
- Ultima baseline runtime verificata: CI #630 e CodeQL #452 sullo SHA esatto 16bd11c3fb7aec704a5505971ddeb8bb41341cc8; 542 test su 10 job CPython 3.11–3.15 × Ubuntu/Windows (Ubuntu 542 pass; Windows 541 pass + 1 skip intenzionale per filesystem case-insensitive).
- SaveStore qualification harness end-to-end su volumi temporanei CI: Ubuntu 43 pass; Windows 42 pass + 1 skip intenzionale. I due test di crash di processo sono stati effettivamente scoperti/eseguiti; nessuna prova di power-loss o qualificazione fisica dei dispositivi.
- DEC-045 runtime implementato in lifesim.reliability con 21 regressioni aggiunte al modulo kernel. Inventario corrente: 563 test (498 kernel, 43 SaveStore, 22 scenari). Full matrix e CodeQL sul nuovo SHA sono in attesa; non dichiarare il gate superato finché entrambi non terminano sullo stesso commit.
- Il modello mantiene distinte onestà, competenza, recall, accesso e fedeltà della comunicazione; accesso è solo un gate; stime basate su evidenza esplicita, campioni rappresentativi e indipendenti, intervalli Wilson, nessun punteggio universale o effetto comportamentale.
- Prossimo task immediato: verificare la matrice completa 563 test su CPython 3.11–3.15 × Ubuntu/Windows e CodeQL sullo SHA esatto, correggendo eventuali regressioni senza modificare schema v28 o comportamento NPC.
