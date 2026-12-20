# Work Tasks and Skill Progression / Attività lavorative e progressione delle abilità

**Status:** PROPOSED — next gameplay layer beyond instant shift completion.

## 1. Why task-level work
A job should be more than a button that grants wages. Work tasks create moment-to-moment choices and connect skill, quality, time, resources, fatigue, coworker relationships and business outcomes.

## 2. Task definition
A task template should define:
- stable task ID and localized name;
- occupation and workplace compatibility;
- required skills and optional tools/materials;
- estimated duration and allowed interruption points;
- quality dimensions and completion criteria;
- wage or piece-rate contribution;
- risk/fatigue modifiers;
- output product/service and downstream effects;
- animation, interaction and audio references.

## 3. Task lifecycle
1. Offered or assigned.
2. Accepted or declined.
3. Preparation and resource check.
4. In progress.
5. Paused, interrupted or resumed if applicable.
6. Submitted for evaluation.
7. Completed, failed or cancelled.
8. Payment and skill/history updates.

Every transition has preconditions and emits a traceable event. Repeating a completion request must not duplicate payment.

## 4. Quality model
Quality can depend on skill, preparation, tools, time pressure, fatigue, task complexity and interruptions. Avoid pure randomness; if uncertainty is used, it should be bounded and seeded for reproducibility.

## 5. Skill growth
Skills improve through relevant practice, instruction and feedback. A task should not grant identical skill points to every participant regardless of contribution. Diminishing returns and proficiency bands can prevent repetitive exploit loops.

## 6. Workday integration
A workday includes arrival, preparation, assigned tasks, breaks, interruptions, coworker/customer interactions, reporting and departure. Schedules and travel determine attendance. Employers should have finite capacity and actual operating hours.

## 7. Player agency
Allow employees to choose task order where plausible, ask for clarification, request help, refuse unsafe or out-of-scope work, negotiate and leave a job. Consequences should be systemic and contextual, not a universal moral score.

## 8. Acceptance tests
- task state transitions reject invalid order;
- interrupted work can resume or cancel without duplication;
- payment occurs at most once;
- task quality uses documented inputs;
- skill growth is linked to relevant work;
- task completion changes a business or service state;
- task state survives save/load.
