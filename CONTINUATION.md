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

- HEAD `main` al momento della riconciliazione: `e66a97de24bc2452068d9dc96b4c03e44bc06df9`; unico branch, nessuna PR aperta. Il runtime è verificato sullo SHA `16bd11c3fb7aec704a5505971ddeb8bb41341cc8`.
- CI #630 e CodeQL #452 hanno entrambi successo sullo SHA esatto; full matrix: 542 test su 10 job CPython 3.11–3.15 × Ubuntu/Windows (Ubuntu 542 pass; Windows 541 pass + 1 skip intenzionale per filesystem case-insensitive).
- Fast targeted validation #19: 27 test script superati su Ubuntu e Windows, più integrity e demo.
- SaveStore qualification harness implementato e verificato end-to-end su volumi temporanei CI: 43 SaveStore test pass su Ubuntu; Windows 42 pass + 1 skip intenzionale. I due test di crash di processo sono stati effettivamente scoperti/eseguiti. Nessuna prova di power-loss o qualificazione fisica dei dispositivi.
- DEC-040–044 sono verificati. Prossimo task non bloccato: progettare la calibrazione contestuale dell'affidabilità delle fonti in document 75, con dimensioni separate per onestà, competenza, qualità del ricordo, accesso e fedeltà della comunicazione; nessuna inferenza di verità dalla dipendenza, nessun punteggio universale o effetto comportamentale.

## Delega decisionale permanente

DEC-038 autorizza l'agente a scegliere autonomamente tutte le decisioni interne. DEC-040/041 hanno implementato il dominio workplace-attendance, claim/assertion immutabili v1, identità canoniche SHA-256, polarità separata e collegamenti evento tipizzati. DEC-042 ha implementato una proiezione read-only e detached della provenienza d'acquisizione per osservazioni, relay, inferenze e contestazioni. Sono presenti 21 regressioni claim/assertion e 17 regressioni acquisition-provenance. I DTO restano non persistenti: non riscrivono eventi, memorie o schema v28. CI #622 e CodeQL #431 hanno verificato 519 test sullo SHA esatto 611f1dcacb8f3e0b0b7d5339ed14e4b80395bfa7 (10 job CI CPython 3.11–3.15 × Ubuntu/Windows; Windows con un solo skip intenzionale per filesystem case-insensitive). DEC-043 ha aggiunto il classificatore claim-relative dimensionato per radice causale, osservatore e percorso informativo; non conta chi osserva un relay come testimone dell'evento originario. Incidente e strumento/canale restano unknown in assenza di ID autorevoli. Sono 22 nuove regressioni; il source inventory di 541 test è verificato da CI #626 e CodeQL #435 sullo SHA esatto 9894d10948e4990ec44f51e428701d880295d73a. DEC-044 applica test mirati alle modifiche localizzate e la matrice completa ai cambi ad alto rischio, settimanalmente e su richiesta. DEC-044 registra la preferenza permanente per verifiche proporzionate al rischio: test mirati per modifiche locali, matrice completa per cambi ad alto rischio, gate settimanale/manuale e release. Il prossimo task è costruire un harness ripetibile e non distruttivo per la qualificazione SaveStore; il nuovo test di serializzazione delete/write ha già superato il modulo mirato su Ubuntu e Windows (Fast targeted #11), con CodeQL #443 sullo stesso SHA. La matrice completa da 542 test resta per il prossimo gate persistence ad alto rischio. Restano vincolanti €0 di spesa, licenze verificabili, sicurezza, privacy e prove fisiche reali.

## Cronologia

La vecchia consegna estesa è stata conservata in [CONTINUATION_HISTORY.md](CONTINUATION_HISTORY.md) esclusivamente come archivio storico. Non usarla per stabilire lo stato attuale, i numeri CI, i gate o il prossimo task: possono contenere checkpoint superati.
