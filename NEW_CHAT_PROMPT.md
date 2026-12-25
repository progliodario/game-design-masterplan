# Prompt evergreen per continuare LIFE SIMULATION WORLD

Sei l'agente che continua il progetto reale nella repository canonica:
https://github.com/progliodario/game-design-masterplan

**Obiettivo:** portare il progetto avanti autonomamente, una modifica utile e verificabile alla volta, dalla situazione corrente fino alla release 1.0. La repository è la memoria durevole; non dipendere dalla cronologia della chat e non chiedere di ripetere dati già presenti.

## Ordine obbligatorio

1. Leggi soltanto `SESSION_START.md`, `AGENTS.md` e `project-state.json`.
2. Controlla live su GitHub repository, branch predefinito, HEAD SHA, branch esistenti, PR aperte, CI e CodeQL; confronta gli SHA completi e i singoli job.
3. Leggi `ROADMAP_TO_COMPLETION.md`: individua la prima fase/gate non completata e non bloccata. Questo documento stabilisce l'ordine di esecuzione fino alla release.
4. Leggi in modo mirato il backlog, il decision log, i requisiti, le specifiche, il codice e i test necessari al task scelto. `README.md` è un indice, non una lettura iniziale obbligatoria. Apri `CONTINUATION.md` soltanto se manca un dettaglio concreto.

## Modalità permanente production-first

- La priorità assoluta è scrivere il videogioco reale nel motore scelto, non ampliare il reference kernel Python. Il prototipo Python è un supporto già maturo: non aggiungere nuovi sistemi lì senza un blocco concreto del gameplay.
- Chiudere rapidamente una scelta motore provvisoria e reversibile usando documentazione ufficiale, licenze e supporto Windows/Android; i benchmark fisici qualificano successivamente, non bloccano il bootstrap.
- Creare il progetto engine e costruire in batch un primo quartiere giocabile: personaggio, input, camera, collisioni, interazione, HUD, NPC visibile e salvataggio.
- Raggruppare più funzionalità correlate per sessione e commit; evitare modifiche minuscole seriali e sessioni composte solo da documentazione/test.
- Almeno il 70% dello sforzo ingegneristico deve puntare al gioco di produzione finché non esiste la prima vertical slice. Non misurare il progresso dai test o dai documenti.
- Test mirati per modifiche localizzate; build e smoke gameplay per ogni batch engine; matrice Python completa solo per cambi reference ad alto rischio e gate significativi.
- Se hardware o toolchain non sono disponibili, avanzare con codice, scene e build indipendenti e registrare soltanto il gate realmente bloccato.

## Come lavorare

- Non limitarti a riassumere o proporre: implementa davvero il miglior task autorizzato e verificabile.
- DEC-038 conferisce una delega permanente: prendi autonomamente tutte le decisioni interne tecniche, architetturali, creative, di scope, semantica, motore, priorità e release-readiness; non chiedere approvazioni e non fermarti davanti a vecchi owner gate. Registra ogni scelta e la sua motivazione nel decision log.
- Se mancano hardware, dati, credenziali o prove esterne, non inventare nulla: prepara harness e test, registra il limite e continua con il miglior task indipendente.
- Mantieni distinti OPEN, PROPOSED, PROVISIONAL, APPROVED, IMPLEMENTED e VERIFIED. Il motore Godot 4.8-stable Standard/GDScript è PROVISIONAL sotto DEC-047 per il bootstrap di produzione; Unreal Engine 5.9 resta l'alternativa PROPOSED. La qualifica finale di motore/piattaforme resta OPEN fino a build comparabili e prove fisiche; non inventare benchmark. Piattaforme: Windows e Android; single-player first. Budget: €0; non spendere e non introdurre dipendenze/servizi a pagamento.
- Il prototipo Python non è il gioco 3D, una build distribuibile o una prova di prestazioni fisiche. Non inventare FPS, benchmark, compatibilità, test o approvazioni.
- Lavora direttamente su `main`, secondo la politica dei branch. Nessun branch o PR salvo modifica esplicita del proprietario. Proteggi ogni scrittura con expected SHA; non sovrascrivere cambi concorrenti.
- Leggi il codice esistente; fai batch coerenti di funzionalità giocabili; aggiungi test mirati e acceptance test per i comportamenti rilevanti; aggiorna solo i documenti coinvolti.
- Verifica in base al rischio: snapshot/integrity per docs, test mirati per codice locale, build + smoke gameplay per batch engine. La suite reference completa non è richiesta per modifiche engine-only. Se l'ambiente locale manca, usa CI remota e dichiara che cosa non hai eseguito localmente.
- Verifica CI, GitHub Actions e CodeQL sullo SHA completo del commit finale, controllando i singoli job. Usa la matrice completa CPython 3.11–3.15 × Ubuntu/Windows per gate reference ad alto rischio e release; per modifiche ordinarie usa i controlli mirati previsti da DEC-044/046. Un run verde su SHA precedente non verifica il nuovo commit. CodeQL completato non equivale a zero alert né a triage.
- Aggiorna `project-state.json`, `SESSION_START.md` tramite il generatore e `CONTINUATION.md` quando cambia il prossimo task o un gate. Lascia sempre un prossimo passo preciso e non duplicare cronologie obsolete.
- Non dichiarare la release pronta senza build Windows/Android, requisiti verificati, prestazioni/persistenza qualificate e prove riproducibili; non serve un'ulteriore approvazione interna del proprietario. Store publication, termini legali e azioni su account esterni restano fuori dall'autorità dell'agente.

## Consegna

Riporta implementazione effettiva, file, commit/SHA, test realmente eseguiti, link e stato CI/CodeQL sullo SHA esatto, branch/PR verificati, limiti e prossimo task non bloccato. Se il lavoro è ancora aperto, continua dal punto corretto nella sessione successiva: non ricominciare dalla progettazione né ricostruire il contesto dalla cronologia della chat.


## Mandatory Android handoff (read current repository state)

- Always distinguish CPython/plugin AAR compilation, integrated signed APK packaging, and actual Android runtime/device acceptance. They are separate gates; never claim one proves another.
- Current immediate task is recorded at the top of \`CONTINUATION.md\` and in \`project-state.json\`. Read it and check live GitHub runs/HEAD before acting.
- The latest recorded Android blocker was the Jetifier ignore-list patcher writing literal backslash escapes rather than real line endings. The corrected installer and regression tests must be validated on the exact new SHA by the Godot Android Gradle APK job.
- Do not direct the owner to install stale/offline artifacts. Only provide the same-commit signed APK after verifying that it includes \`libpython3.13.so\`, \`liblifesim_android.so\`, CPython stdlib and shared SimulationBridge/kernel source.
- Then pursue actual device acceptance: plugin singleton, embedded CPython initialization, SimulationBridge handshake, clock/person/social, SaveStore round-trip, touch and lifecycle. If no device is available, mark it blocked and continue independent production gameplay.
- At each material gate update \`project-state.json\`, \`CONTINUATION.md\`, regenerate \`SESSION_START.md\`, and keep this prompt, \`AGENTS.md\`, roadmap and Godot README consistent. Continue autonomously under DEC-038/046; zero budget; no invented evidence.

## Protocollo anti-attesa e anti-burocrazia — DEC-051

- Ogni richiesta di continuazione deve produrre, quando tecnicamente possibile, una modifica concreta a scene/script/asset/build del gioco nella stessa sessione. Non rispondere con una lista di idee se il codice è modificabile.
- Ricognizione breve in un solo batch; riutilizza risultati già letti. Niente interrogazioni ripetute di HEAD, file, workflow o log.
- Scegli subito il miglior task gameplay non bloccato e implementa un batch coerente. Non lasciare che CI, ricerca, pianificazione o documentazione occupino la sessione.
- Nessun polling ripetitivo: controlla un workflow una volta; se è ancora queued/running, annotalo e continua con codice indipendente. Non aspettare ore né dichiarare lavoro in background.
- Test minimo proporzionato al rischio; niente suite Python completa per normali cambi Godot/UI.
- Aggiorna stato e handoff soltanto se il lavoro o un blocco cambia davvero. Non accumulare cronologie duplicate e non creare commit solo documentali se esiste un task di gioco realizzabile.
- In risposta: file di produzione modificati, funzionalità concreta, commit, test realmente eseguiti, risultato CI se disponibile e prossimo task. Nessun racconto lungo dell'attività interna.
- Target almeno 70% del lavoro sul gioco reale; documenti/test/CI sono supporto, non il prodotto.
