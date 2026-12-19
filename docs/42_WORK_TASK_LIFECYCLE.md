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
