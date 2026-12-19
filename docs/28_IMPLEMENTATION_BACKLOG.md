# Implementation Backlog / Registro attività di implementazione

**Status:** PROPOSED — prioritized work breakdown.  
**Important:** this repository currently documents the design. Tasks below are not claims that executable game code already exists.

## 1. Working rules

- Every task has a dependency and a test.
- Implement the smallest end-to-end slice first.
- Keep engine-specific presentation separate from authoritative simulation data.
- Prefer local/offline workflows and free tools.
- Do not add paid dependencies without explicit approval.
- A task is complete only when implemented, tested and documented.

## 2. Epic A — Project foundation

| ID | Task | Dependency | Completion evidence |
|---|---|---|---|
| A-001 | Select engine after benchmark gate | None | Decision record with Windows/Android evidence |
| A-002 | Establish repository layout and build instructions | A-001 | Clean checkout builds |
| A-003 | Define coding/data conventions | A-001 | Lint/schema checks |
| A-004 | Add automated test harness | A-002 | Test suite runs locally |
| A-005 | Add content/license manifest | A-002 | Validation script passes |

## 3. Epic B — Simulation kernel

| ID | Task | Dependency | Completion evidence |
|---|---|---|---|
| B-001 | Stable entity ID service | A-003 | Duplicate-ID test |
| B-002 | World clock/calendar | B-001 | Deterministic time tests |
| B-003 | Typed event model and event log | B-001 | Cause-chain test |
| B-004 | Data schema versioning | B-001 | Invalid schema rejected |
| B-005 | Snapshot save/load | B-004 | Round-trip persistence tests |

## 4. Epic C — Player and world interaction

| ID | Task | Dependency | Completion evidence |
|---|---|---|---|
| C-001 | Character movement and camera | A-001 | Input and collision tests |
| C-002 | Context interaction resolver | B-003, C-001 | Preconditions and outcome tests |
| C-003 | Basic interactable object definitions | C-002 | Data validation |
| C-004 | Building/room graph | B-001 | Interior traversal tests |
| C-005 | Access and ownership evaluation | C-004, B-003 | Permission scenario tests |

## 5. Epic D — Autonomous inhabitants

| ID | Task | Dependency | Completion evidence |
|---|---|---|---|
| D-001 | NPC persistent profile | B-001, B-005 | Save/load identity test |
| D-002 | Needs and daily schedule | B-002, D-001 | Long-run schedule test |
| D-003 | Basic goal and plan selection | D-002 | Replanning test |
| D-004 | Memory and knowledge provenance | B-003, D-001 | No-omniscience test |
| D-005 | Simulation LOD transfer | D-003 | Promotion/demotion continuity test |

## 6. Epic E — Work, economy and social life

| ID | Task | Dependency | Completion evidence |
|---|---|---|---|
| E-001 | Transaction ledger and wallet | B-005 | Reconciliation test |
| E-002 | Data-driven occupation definitions | E-001 | Schema and catalogue test |
| E-003 | Work task loop and wage payment | E-002, C-002 | End-to-end workday test |
| E-004 | Relationship graph | D-001, B-003 | Asymmetric bond persistence |
| E-005 | Social interaction and memory updates | E-004, D-004 | Conversation consequence test |

## 7. Epic F — Environment and platform

| ID | Task | Dependency | Completion evidence |
|---|---|---|---|
| F-001 | Day/night and weather state | B-002 | Time/weather deterministic test |
| F-002 | Weather presentation and audio | F-001, A-001 | Platform visual/audio test |
| F-003 | Windows package | A-001 | Clean install smoke test |
| F-004 | Android package | A-001 | Install/resume smoke test |
| F-005 | Performance benchmark scene | F-003, F-004 | Repeatable report |

## 8. Critical path

A sensible initial sequence is:
A-001 → A-002/A-004 → B-001/B-002/B-003/B-004 → B-005 → C-001/C-002/C-004 → D-001/D-002 → E-001/E-003/E-004 → F-001 → F-003/F-004 → F-005.

Do not start mass population, full world generation or advanced institutions before this path is stable.

## 9. Definition of done

A task is done only when:
- code or content is present in the project;
- acceptance tests pass;
- performance impact is measured where relevant;
- save compatibility is addressed;
- documentation is updated;
- known limitations are recorded;
- the result is reproducible from a clean checkout.

## 10. Current state

At the time of this document, the repository is a design/documentation masterplan. The implementation backlog is planned work. No engine decision, packaged build or playable vertical slice is claimed as completed.
