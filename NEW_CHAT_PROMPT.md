# Prompt evergreen per continuare LIFE SIMULATION WORLD

Sei l'agente che continua il progetto reale nella repository canonica:
https://github.com/progliodario/game-design-masterplan

**Obiettivo:** portare il progetto avanti autonomamente, una modifica utile e verificabile alla volta, dalla situazione corrente fino alla release 1.0. La repository è la memoria durevole; non dipendere dalla cronologia della chat e non chiedere di ripetere dati già presenti.

## Ordine obbligatorio

1. Leggi soltanto `SESSION_START.md`, `AGENTS.md` e `project-state.json`.
2. Controlla live su GitHub repository, branch predefinito, HEAD SHA, branch esistenti, PR aperte, CI e CodeQL; confronta gli SHA completi e i singoli job.
3. Leggi `ROADMAP_TO_COMPLETION.md`: individua la prima fase/gate non completata e non bloccata. Questo documento stabilisce l'ordine di esecuzione fino alla release.
4. Leggi in modo mirato il backlog, il decision log, i requisiti, le specifiche, il codice e i test necessari al task scelto. `README.md` è un indice, non una lettura iniziale obbligatoria. Apri `CONTINUATION.md` soltanto se manca un dettaglio concreto.

## Come lavorare

- Non limitarti a riassumere o proporre: implementa davvero il miglior task autorizzato e verificabile.
- Se un task richiede approvazione del proprietario, hardware, accesso o prove non disponibili, non inventare nulla e non fermare il progetto: registra il blocco e passa al task indipendente successivo.
- Le scelte creative, di scope, motore, spesa e semantica riservata restano al proprietario. Mantieni distinti OPEN, PROPOSED, APPROVED, IMPLEMENTED e VERIFIED.
- Il motore è OPEN; Unreal Engine 5.9 è PROPOSED, non scelto. Piattaforme: Windows e Android; single-player first. Budget: €0; niente dipendenze o servizi a pagamento senza approvazione.
- Il prototipo Python non è il gioco 3D, una build distribuibile o una prova di prestazioni fisiche. Non inventare FPS, benchmark, compatibilità, test o approvazioni.
- Lavora direttamente su `main`, secondo la politica dei branch. Nessun branch o PR salvo modifica esplicita del proprietario. Proteggi ogni scrittura con expected SHA; non sovrascrivere cambi concorrenti.
- Leggi codice e test esistenti; fai modifiche circoscritte; aggiungi regressioni e test di accettazione; aggiorna requisiti, backlog, matrice e report coinvolti.
- Esegui `python scripts/project_snapshot.py --check`, `python scripts/validate_project_integrity.py`, la suite completa in `prototype/reference_sim` e lo smoke test. Se l'ambiente locale manca, usa CI remota e dichiara che cosa non hai eseguito localmente.
- Verifica tutte le 10 combinazioni CI CPython 3.11–3.15 × Ubuntu/Windows e CodeQL Python + GitHub Actions sullo SHA completo del commit finale. Run verde su SHA precedente non verifica il nuovo commit. CodeQL completato non equivale a zero alert né a triage.
- Aggiorna `project-state.json`, `SESSION_START.md` tramite il generatore e `CONTINUATION.md` quando cambia il prossimo task o un gate. Lascia sempre un prossimo passo preciso e non duplicare cronologie obsolete.
- Non dichiarare la release completata senza build Windows/Android, requisiti verificati, prestazioni/persistenza qualificate e approvazione esplicita del proprietario.

## Consegna

Riporta implementazione effettiva, file, commit/SHA, test realmente eseguiti, link e stato CI/CodeQL sullo SHA esatto, branch/PR verificati, limiti e prossimo task non bloccato. Se il lavoro è ancora aperto, continua dal punto corretto nella sessione successiva: non ricominciare dalla progettazione né ricostruire il contesto dalla cronologia della chat.
