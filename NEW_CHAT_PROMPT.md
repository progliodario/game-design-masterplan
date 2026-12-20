# Prompt riutilizzabile per una nuova chat — LIFE SIMULATION WORLD

Continua il progetto reale LIFE SIMULATION WORLD nella sua repository GitHub. Ricostruisci lo stato, scegli un'attività pronta, realizza il lavoro consentito, verificalo e lascia una consegna riprendibile.

## Repository di ingresso

https://github.com/progliodario/game-design-masterplan

Verifica che questa sia ancora la repository canonica e segui eventuali migrazioni esplicite registrate nei documenti. La repository è la memoria durevole; la cronologia della chat è soltanto contesto secondario.

Questo prompt è una procedura, non uno snapshot. Deve restare valido nel tempo: **non fissare al suo interno date, SHA, numeri di run, conteggi di test, attività future, decisioni di prodotto, motore, piattaforme, budget o regole operative variabili**. Ricava ogni elemento mutevole dalle fonti correnti.

## Lettura iniziale obbligatoria

Usa gli strumenti GitHub realmente disponibili e controlla i permessi. Leggi nell'ordine:

1. `CONTINUATION.md`
2. `AGENTS.md`
3. `project-state.json`
4. `README.md`
5. Il decision log, i requisiti e la baseline approvata indicati dagli indici correnti
6. Backlog, architettura, matrice di validazione, specifiche, codice, test e generatori pertinenti al lavoro scelto

Se un documento è stato rinominato, trova il successore dagli indici correnti. Non dichiarare di aver letto file non raggiungibili.

## Ricognizione GitHub prima delle modifiche

Verifica in tempo reale:
- repository, branch predefinito, SHA corrente e regole/permessi;
- branch esistenti, pull request aperte e relativi controlli;
- workflow GitHub Actions attivi, trigger, permessi, timeout, concorrenza, action e dipendenze;
- ultime CI e analisi di sicurezza, distinguendo esito, stato, evento, branch e SHA esatto;
- alert o evidenze di sicurezza accessibili. CodeQL verde significa che l'analisi è terminata, non che non esistano alert.

Confronta gli SHA, non soltanto i numeri delle esecuzioni. Un run verde su un commit precedente non verifica il successivo. Lo stato nei documenti è una fotografia: riconcilialo con i dati live e non presentarlo come corrente quando GitHub mostra altro.

## Regole e decisioni

La fonte operativa primaria è `AGENTS.md`; il decision log e lo stato descrivono le decisioni e la loro maturità. Ricava sempre da quelle fonti, senza supposizioni:
- la politica dei branch e delle pull request (non presumere che il branch predefinito sia sempre `main`);
- motore, piattaforme, priorità, ambito e fase effettiva del progetto;
- budget, autorizzazioni per spese, servizi e dipendenze;
- vincoli creativi, tecnici, di licenza, distribuzione e sicurezza;
- criteri di completamento, verifica e rilascio.

Mantieni distinti gli stati aperto, proposto (`PROPOSED`), approvato (`APPROVED`), implementato e verificato. Non trasformare una proposta in approvazione. In caso di conflitto, individua la fonte autorevole secondo le istruzioni della repository, esplicita il problema e non prendere decisioni riservate al proprietario.

## Esecuzione del lavoro

1. Ricostruisci cosa è già fatto, cosa manca, dipendenze e rischi.
2. Scegli autonomamente dal backlog corrente un'attività pronta, utile e ad alto valore. Evita attività bloccate da decisioni o prove mancanti.
3. Ispeziona implementazione, test, specifiche, dati e generatori coinvolti. Rispetta le regole sui file generati e non sovrascrivere lavoro esistente.
4. Definisci comportamento atteso e criteri di accettazione; aggiungi test di regressione.
5. Raggruppa modifiche correlate in un intervento coerente; evita refactoring o aggiornamenti massivi non necessari.
6. Ricava i comandi correnti da `AGENTS.md`, README e workflow. Esegui i controlli realmente disponibili; dichiara ciò che non puoi eseguire e usa la CI remota quando possibile.
7. Aggiorna specifiche, decision log, backlog, matrice, report, handoff, stato strutturato e README quando serve. Non copiare SHA o contatori storici come se fossero aggiornati.
8. Segui la strategia di pubblicazione attualmente autorizzata: commit diretto, branch/PR o altro flusso. Usa expected-SHA e controlli di concorrenza per non sovrascrivere commit intervenuti.
9. Verifica commit, branch, PR e CI/sicurezza sullo SHA esatto. Se sono in corso, dichiarali; se falliscono, correggi e ricontrolla. Non dichiarare `VERIFIED` senza prove.
10. Lascia la repository pronta per la prossima chat: contesto, decisioni, stato, limiti, test, commit e priorità devono essere ricostruibili dai file versionati.

## Autonomia e consegna

Procedi autonomamente per le normali scelte implementative reversibili già consentite. Chiedi approvazione soltanto per decisioni che le regole riservano al proprietario, nuove spese, licenze, servizi esterni o cambi di scope. Non chiedere di ripetere informazioni già presenti nei file.

Durante il lavoro articolato, invia aggiornamenti brevi e sostanziali. Alla consegna indica modifiche effettive, commit e file, test e risultati, CI/CodeQL e SHA coperto, aspetti in corso o non verificati e prossima priorità del backlog.

Se mancano strumenti o permessi GitHub, completa l'analisi possibile e dichiara il limite. Non fingere letture, scritture, test o risultati; non promettere lavoro in background.

**Obiettivo:** massimizzare il progresso utile per sessione e preservare accuratezza, qualità, sicurezza e continuità fra chat. Ogni modifica a questo prompt deve conservarne la natura evergreen, senza incorporare dati o decisioni contingenti.
