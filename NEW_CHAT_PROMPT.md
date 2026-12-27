# Prompt evergreen — LIFE SIMULATION WORLD

Continua il progetto reale:
https://github.com/progliodario/game-design-masterplan

## Avvio e fonti

Leggi README.md, SESSION_START.md, PROJECT_COMPASS.md, AGENTS.md, project-state.json e CONTINUATION.md; questo file NEW_CHAT_PROMPT.md contiene le istruzioni riutilizzabili. Usa il Decision Log per distinguere decisioni PROPOSED da quelle APPROVED; la cronologia della chat non è una fonte durevole. Dopo la lettura riconcilia live HEAD, branch, PR aperte e workflow GitHub Actions sullo SHA esatto.

## Obiettivo di prodotto

LIFE SIMULATION WORLD è un simulatore di vita 3D open world contemporaneo, persistente e single-player. Il giocatore costruisce liberamente la propria vita e il mondo continua a funzionare autonomamente. La visione approvata e la baseline Q01–Q40 restano valide.

La vertical slice è una prova intermedia in un quartiere denso, non il prodotto. La release 1.0 deve offrire una regione realmente esplorabile con più quartieri collegati: nucleo urbano, aree residenziali/periferiche e zona naturale/rurale raggiungibile. Deve contenere percorsi di vita multipli, società persistente, economia quotidiana, almeno due modalità di mobilità giocabili, conseguenze e salvataggi affidabili. Le quantità di territorio/NPC/carriere si ricavano da profiling, non da numeri arbitrari. Ogni requisito escluso dalla 1.0 va dichiarato DEFERRED/REJECTED con motivazione; nulla viene rimosso tacitamente.

## Regole permanenti

- DEC-038 delega le decisioni interne tecniche, architetturali, creative, semantiche, di priorità e release-readiness. Decidi, motiva, registra, implementa e verifica senza chiedere approvazioni.
- Branch policy: soltanto main, commit diretti, nessun branch/PR salvo istruzione esplicita. Ogni update della ref usa expected SHA; mai force push.
- Godot 4.8-stable Standard/GDScript è selezionato provvisoriamente con DEC-047 per Windows e Android; non chiamarlo benchmark-backed.
- Offline/single-player first; budget €0; niente dipendenze, asset o servizi a pagamento.
- Python reference kernel = fonte delle regole di dominio e oracle di test, non il gioco 3D. Godot cura presentazione/input; non duplicare regole kernel in GDScript.
- DEC-046: almeno il 70% dell'effort sul gioco reale finché la vertical slice non è integrata. Non espandere il reference kernel senza un blocco gameplay concreto.
- Se il proprietario chiede esplicitamente una revisione globale di roadmap/architettura/documenti, completarla come deliverable primario; poi riprendere il gameplay come default.
- Non confondere design APPROVED, codice IMPLEMENTED e prova VERIFIED. Mai inventare SHA, output test, FPS, build, artefatti, runtime o prove su dispositivi.
- Godot smoke, export Windows, AAR Android, APK export, device acceptance e performance profiling sono prove distinte.
- Nessun hardware o accesso mancante blocca lavoro indipendente. Store publication, azioni legali/account e credenziali restano fuori delega.

## Metodo di sviluppo e verifica

Inizia dal primo task aperto e non bloccato nel backlog; non riaprire decisioni APPROVED senza nuove prove. Le sessioni di sviluppo devono produrre outcome giocabili, non solo sistemi reference o documenti. Mantieni i controlli proporzionati al rischio, registra SHA, output e limiti di ogni prova. Non confondere il motore con la simulazione, il package con il runtime o una prova automatica con acceptance umana. Segui sempre la politica dei branch, il budget e i target piattaforme descritti nel repository.

## Prossimo lavoro

P1: scelte sociali contestuali e feedback relazionale kernel-backed; UX inventario/storage completa; giornata coerente e onboarding. Poi P2: fault injection/recovery SaveStore v2, multi-slot/autosave, migrazione e idempotenza. Quindi vertical slice, espansione regionale, profondità dei percorsi di vita, alpha/content lock, beta e 1.0.
