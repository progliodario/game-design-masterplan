# Reference Simulation Kernel

Engine-independent Python reference prototype for validating core simulation rules. It is not the playable game, has no graphics and does not select the final engine.

## Included systems
- Stable person, building and job identifiers.
- World clock, daily schedule recurrence, hourly need updates and arrival-time-aware NPC commutes.
- Hunger, thirst, hygiene, fatigue, stress and social-contact pressure.
- Home assignment with capacity and occupancy consistency.
- Skill-gated hiring and structured work-task lifecycle (offer, acceptance, preparation, active work, pause/resume, submission, approval, failure/cancellation, exactly-once payment and skill growth).
- Directed relationship dimensions and causal event history.
- Contextual object interactions with public/private/restricted access, ownership and granted permissions.
- JSON snapshot round-trip with schema and reference validation.
- Route graph with mode-aware shortest-time pathfinding, player travel and persistent NPC journeys with arrival deadlines.
- Regional weather states (temperature, rain/snow, wind and visibility) that alter travel times by transport mode.
- Scheduled regional weather transitions applied on the simulation clock and persisted across saves.
- Deterministic sample district scenario.

## Test status

**48 tests passed** in GitHub Actions on Python 3.11, including work-task lifecycle, exactly-once payment, schema migration, NPC commutes, weather-aware routing, scheduled weather transitions and the demo district's daily weather change. [View CI run](https://github.com/progliodario/game-design-masterplan/actions/runs/50553300881).

## Run tests
```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```
Python 3.10+ recommended. No third-party dependencies.

## Run sample scenario
```bash
PYTHONPATH=src python run_demo.py
```

## Current limitations
- In-memory simulation; JSON round-trip is not a production crash-safe save system. Schema v2-v5 snapshots are migrated to v6.
- NPC commute planning uses authored route minutes and fixed modes; there is no traffic, congestion, timetable service, dynamic closure, rerouting or full navigation. Cross-midnight arrival windows are not yet modeled. Weather forecasts can now schedule deterministic regional state changes on the simulation clock. A physical climate/front generator and seasonal forecast model remain future work.
- Need rates are scaffolding values, not final balance or scientific physiology.
- Employer accounts are synthetic prototype entities with a large test balance.
- No UI, rendering, networking, engine integration or packaged game.

This prototype validates data rules and exposes design gaps. It must not be mistaken for a playable vertical slice.
