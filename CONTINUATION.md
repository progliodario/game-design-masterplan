# CONTINUATION — handoff operativo LIFE SIMULATION WORLD

> Leggere questo file soltanto se `SESSION_START.md`, `AGENTS.md`, `project-state.json` e `ROADMAP_TO_COMPLETION.md` non bastano a chiarire il passaggio di consegne. Le conversazioni precedenti sono contesto secondario: la repository è la memoria durevole. La politica attuale prevede di lavorare direttamente su main, con commit direttamente su `main`.

## Stato operativo sintetico

- La roadmap canonica da seguire fino alla release 1.0 è [ROADMAP_TO_COMPLETION.md](ROADMAP_TO_COMPLETION.md).
- Lo stato strutturato, i gate attivi e il prossimo task sono in [project-state.json](project-state.json); la fotografia iniziale è [SESSION_START.md](SESSION_START.md).
- Le regole permanenti sono in [AGENTS.md](AGENTS.md), il prompt riutilizzabile è [NEW_CHAT_PROMPT.md](NEW_CHAT_PROMPT.md).
- Il prototipo Python è un reference kernel engine-independent, non il gioco 3D e non una build di piattaforma.
- Motore OPEN; Unreal Engine 5.9 PROPOSED; piattaforme Windows/Android; single-player first; budget €0; branch main-only.

## Ripresa senza ricostruire il passato

1. Eseguire le verifiche GitHub live richieste da `AGENTS.md`.
2. Seguire la prima fase/gate non completata e non bloccata in `ROADMAP_TO_COMPLETION.md`.
3. Per il task scelto consultare solo backlog, decisioni, requisiti, specifiche, codice e test pertinenti.
4. Completare implementazione, regressioni, documentazione, revisione, commit e verifica CI/CodeQL sullo SHA esatto.
5. Aggiornare lo stato e lasciare il successivo task non bloccato.

## Gate noto da non saltare

I documenti 75 e 76 definiscono soltanto un contratto PROPOSED per dipendenza delle prove, identità dei claim e collegamento agli incidenti. Prima di introdurre claim/link runtime serve l'approvazione del proprietario per un dominio limitato e il suo vocabolario tipizzato. In attesa, il lavoro indipendente sulla qualificazione SaveStore e la preparazione del benchmark engine può continuare. Non trasformare il blocco in una scelta autonoma.

## Cronologia

La vecchia consegna estesa è stata conservata in [CONTINUATION_HISTORY.md](CONTINUATION_HISTORY.md) esclusivamente come archivio storico. Non usarla per stabilire lo stato attuale, i numeri CI, i gate o il prossimo task: possono contenere checkpoint superati.
