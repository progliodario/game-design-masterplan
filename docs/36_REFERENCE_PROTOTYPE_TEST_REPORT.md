# Reference Prototype Test Report / Rapporto test del prototipo

**Status:** VERIFIED — local Python reference test run.  
**Scope:** engine-independent logic prototype only; not a packaged game.

## 1. Current verified coverage

A local run of the reference simulation test suite completed successfully:

- **28 tests passed**
- **0 failures**
- Python standard library only; no third-party dependency.

Coverage includes:
- duplicate identity rejection;
- world time advancement and prevention of reverse time;
- daily schedule recurrence;
- hourly need updates and need bounds;
- directed/asymmetric relationships;
- transaction balance and insufficient-funds behaviour;
- home capacity, reassignment and occupancy consistency;
- qualification-gated hiring and wage payment;
- snapshot round-trip and schema/reference rejection;
- contextual public/private interactions and explicit permissions; route graph shortest-time pathfinding, mode restrictions and travel-time advancement;
- sample district population and cross-system scenario continuity.

## 2. Reproduction

From `prototype/reference_sim`:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

The expected result is 28 passing tests. The test report should be regenerated after every code change; it is not a permanent guarantee.

## 3. What this does not verify

- Unreal Engine or Godot integration;
- 3D rendering, animation, audio or user interface;
- Windows or Android packaged builds;
- sustained frame rate, memory, thermal behaviour or battery use;
- production-grade crash-safe storage;
- complex NPC planning, pathfinding or realistic city simulation;
- legal, medical or economic realism.

## 4. Known prototype limitations

- The world is in-memory; JSON snapshot round-trip is a logic test, not atomic disk persistence.
- Schedule entries are simple time-of-day triggers without route feasibility.
- Needs rates are provisional scaffolding values.
- Employer accounts are synthetic prototype entities.
- Interactable access uses a small fixed verb set.
- No concurrency, multiplayer or network persistence is implemented.

## 5. Next engineering gates

1. Add location-aware schedules and a small route graph.
2. Add object/building room relationships and occupancy.
3. Add a task state machine for work rather than instant shift completion.
4. Add event-driven NPC replanning and knowledge provenance.
5. Add durable file-save tests with corruption and interruption simulations.
6. Only then integrate the simulation layer into the selected 3D engine.

## 6. Interpretation

The test result demonstrates that selected rules can be executed and checked in a small reference model. It does not mean the final game or vertical slice is implemented.
