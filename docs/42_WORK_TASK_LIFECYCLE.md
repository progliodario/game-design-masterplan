# Work Task Lifecycle / Ciclo degli incarichi lavorativi

## Purpose
Work is a persistent simulation process, not an instant button that grants wages. A task records its worker, job, planned duration, wage rate snapshot, progress, state timestamps and eventual payment transaction.

## State model
`offered -> accepted -> preparing -> in_progress <-> paused -> submitted -> completed`

A task may also move to `failed` or `cancelled` before completion. Terminal states cannot be reopened. Starting directly from `accepted` is supported when preparation is unnecessary.

## Rules
- Task creation requires an existing employee-job relationship, a positive hourly wage and a passing qualification gate. Unpaid/volunteer tasks are not yet modeled.
- Progress is only accepted while active, must be positive and cannot exceed the planned duration.
- World time advances as work progresses, so schedules and needs continue to evolve.
- Submission requires all planned minutes to be recorded.
- Approval pays the wage captured when the task was offered, not a later edited job wage.
- Payment is represented by one ledger transaction. Repeating approval returns that same transaction and cannot pay twice.
- Completing a task grows general work experience and, where applicable, the job's required skill.
- Failure and cancellation are explicit, logged outcomes and do not pay wages in this prototype.
- Snapshot schema v3 persists tasks and counters; schema v2 snapshots are migrated with an empty task collection.

## Deliberate limitations
This is a deterministic rules prototype. It does not yet model breaks, overtime, variable productivity, quality inspection, customer satisfaction, shift staffing, employer liquidity, payroll taxes, contracts, labor law or worker protection systems. Those should be separate systems rather than hidden inside task completion.

## Next integration
Connect NPC schedule planning to task start/end windows, route feasibility and workplace presence. Then add business-owned budgets, shift rosters and task-specific performance/quality outcomes.

## Scopo (Italiano)
Il lavoro deve essere un processo persistente della simulazione, non un pulsante che accredita immediatamente denaro. Ogni incarico registra lavoratore, mansione, durata prevista, tariffa oraria congelata al momento dell'offerta, avanzamento, stato, date e transazione di pagamento finale.

## Modello degli stati
`offered -> accepted -> preparing -> in_progress <-> paused -> submitted -> completed`

Un incarico può inoltre terminare in `failed` o `cancelled`. Gli stati terminali non possono essere riaperti. Se la preparazione non è necessaria, è consentito iniziare direttamente dopo l'accettazione.

## Regole
- La creazione richiede che la persona sia già assunta per quella mansione, abbia i requisiti richiesti e che la tariffa oraria sia positiva. Il lavoro non retribuito e volontario non è ancora modellato.
- L'avanzamento è possibile soltanto durante il lavoro attivo; i minuti devono essere positivi e non possono superare la durata prevista.
- Il tempo del mondo avanza insieme al lavoro: orari, bisogni e altri sistemi continuano ad aggiornarsi.
- La consegna è possibile solo dopo aver registrato tutti i minuti previsti.
- L'approvazione paga la tariffa memorizzata quando l'incarico è stato offerto, anche se in seguito la mansione cambia retribuzione.
- Il pagamento è una singola transazione contabile. Una seconda chiamata all'approvazione restituisce la transazione già creata e non paga di nuovo.
- Il completamento aumenta l'esperienza lavorativa generale e, quando prevista, l'abilità specifica della mansione.
- Fallimento e annullamento sono esiti espliciti e registrati; in questo prototipo non producono pagamento.
- Lo snapshot schema v3 salva incarichi e contatori; gli snapshot schema v2 vengono migrati creando una raccolta di incarichi vuota.

## Limiti deliberati
È un prototipo deterministico delle regole. Non simula ancora pause, straordinari, produttività variabile, controlli qualità, soddisfazione dei clienti, turnazione, liquidità aziendale, imposte sul lavoro, contratti, diritto del lavoro o tutele dei lavoratori. Questi elementi dovranno diventare sistemi distinti, non logica nascosta nel completamento dell'incarico.

## Integrazione successiva
Collegare la pianificazione degli NPC alle finestre orarie degli incarichi, alla raggiungibilità tramite percorsi e alla presenza sul posto di lavoro. In seguito aggiungere budget delle aziende, turni, qualità e valutazione delle prestazioni.
