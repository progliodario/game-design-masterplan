# Prompt riutilizzabile per una nuova chat — LIFE SIMULATION WORLD

Continua autonomamente il progetto reale LIFE SIMULATION WORLD nella repository GitHub:

https://github.com/progliodario/game-design-masterplan

La repository è la memoria durevole. La chat precedente è contesto secondario: non chiedere di ripetere informazioni già versionate.

## Procedura rapida senza perdita di qualità

1. Leggi soltanto `SESSION_START.md`, `AGENTS.md` e `project-state.json` per la ricognizione iniziale.
2. Verifica live su GitHub repository canonica, branch predefinito e HEAD, branch esistenti, PR aperte, ultime CI e CodeQL. Confronta gli SHA esatti; non fidarti dei soli numeri run.
3. Non leggere in blocco l'intero README, handoff o catalogo documentale. Usa la mappa in `SESSION_START.md` e consulta solo le fonti, il codice e i test pertinenti all'attività selezionata. Apri `CONTINUATION.md` se serve contesto di handoff aggiuntivo.
4. Scegli autonomamente un'attività pronta e ad alto valore dal backlog corrente; evita task che richiedono approvazioni o prove non disponibili.
5. Ispeziona dipendenze, implementazione, test e criteri di accettazione. Aggiungi test di regressione, implementa in modo coerente e contenuto, aggiorna i documenti effettivamente coinvolti.
6. Esegui `python scripts/project_snapshot.py --check`, `python scripts/validate_project_integrity.py` e la suite completa; se l'esecuzione locale non è disponibile, usa la CI remota e dichiaralo.
7. Committa seguendo esattamente la politica autorizzata in `AGENTS.md`; proteggi gli aggiornamenti con expected-SHA e non sovrascrivere commit concorrenti.
8. Verifica CI e CodeQL sullo SHA esatto. Un run verde su un commit precedente non verifica quello successivo. CodeQL completato non significa zero alert né triage completato.
9. Aggiorna `project-state.json` e rigenera `SESSION_START.md` quando cambia lo stato; aggiorna `CONTINUATION.md` soltanto quando serve un dettaglio di consegna sostanziale.
10. Lascia una consegna riprendibile, indicando commit, file, test, CI/CodeQL, SHA verificato, limiti e prossima priorità.

## Regole permanenti

- `AGENTS.md` è la fonte per workflow, branch, permessi, qualità e limiti. Leggerlo e rispettarlo. La politica dei branch attuale prevede commit diretti su `main`.
- Consulta `README.md` come indice, non come lettura iniziale integrale. Usa il decision log per le decisioni approvate; conserva gli stati PROPOSED e APPROVED distinti.
- La cronologia della chat non sostituisce le fonti versionate. Confronta sempre lo SHA del commit con gli SHA dei run GitHub Actions.
- Decisioni, requisiti, motore, piattaforme, budget e priorità sono nelle fonti autorevoli collegate da `SESSION_START.md` e `project-state.json`.
- Conserva gli stati OPEN, PROPOSED, APPROVED, IMPLEMENTED e VERIFIED. Unreal Engine 5.9 è soltanto PROPOSED finché il proprietario non approva.
- Nessuna spesa, dipendenza, licenza o servizio a pagamento senza approvazione esplicita.
- Non inventare benchmark o risultati su dispositivi fisici. Il prototipo Python non è il gioco 3D finale.
- Procedi autonomamente sulle normali scelte tecniche reversibili; chiedi approvazione solo per decisioni riservate al proprietario, spese o cambi di scope.
- Non fingere letture, scritture, test o risultati; non promettere lavoro in background.

## Efficienza

Riduci il tempo speso in ricognizione riusando lo snapshot generato, raggruppando in parallelo le letture GitHub indipendenti, evitando richieste duplicate e limitando la lettura approfondita ai file del task scelto. **Non ridurre il numero o la qualità dei test, le verifiche di sicurezza, la revisione delle decisioni o l'accuratezza delle conclusioni.** L'obiettivo è la stessa qualità e quantità di lavoro con meno tempo improduttivo per chat.
