# Simulation Observability and Debug Tools / Osservabilità e strumenti di debug

**Status:** PROPOSED — developer-only diagnostics.

## 1. Goal
Complex emergent simulation must be inspectable. Developers need to answer why an NPC acted, why a route failed, why access was denied or why money changed without guessing from visual behaviour.

## 2. Required inspectors
- entity inspector by stable ID;
- person needs, schedule, location, job and skills;
- active plan and missed commitments;
- relationship edges from both perspectives;
- memory and knowledge provenance;
- building occupancy and access rules;
- interactable state and last actor;
- route graph, selected path and edge restrictions;
- transaction ledger and account reconciliation;
- event timeline with causal participants.

## 3. Simulation controls
Developer-only tools may pause time, step minute/hour/day, change deterministic seed, replay a scenario, force a region tier and compare before/after snapshots. These tools must not ship enabled in ordinary player builds.

## 4. Performance telemetry
Record update time by system, active agent counts by simulation tier, path queries, event volume, memory usage and streaming activity. Identify expensive outliers rather than relying only on total frame rate.

## 5. Deterministic reproduction
A bug report should capture build revision, world seed, save version, world timestamp and relevant event history. Deterministic replay is a target, but floating-point and platform differences must be accounted for.

## 6. Acceptance tests
- major simulation decisions expose a traceable cause;
- diagnostics do not mutate authoritative state unless explicitly in a test mode;
- developer controls are inaccessible in player release builds;
- telemetry overhead is measured;
- issue reports can reproduce known test scenarios.
