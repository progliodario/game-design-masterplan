# Reference Simulation Kernel

This is an engine-independent, executable reference prototype for validating core simulation rules before committing to an engine-specific implementation.

It is **not** the playable game, not a graphics prototype and not a final architecture decision. It currently demonstrates stable person IDs, a world clock, causal event records, directed relationship dimensions, a transaction ledger, simple scheduled actions and JSON snapshots.

## Run

From this directory:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Python 3.10+ recommended. No third-party dependencies.

## Current limitations

- In-memory prototype; JSON snapshot export only, no production save recovery.
- Simple time-of-day schedule matching; no pathfinding or autonomous planner.
- No UI, rendering, networking, engine integration or packaged game.
- Transaction rollback is not yet a full persistent database transaction.
- Event IDs are sequential within one runtime and need a production-grade persistence strategy.

The prototype exists to test invariants and expose design gaps, not to imply production readiness.
