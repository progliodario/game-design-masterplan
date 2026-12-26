# Public Transport Service Closures / Chiusure dei servizi di trasporto pubblico

## Scope
Transit lines can be temporarily or permanently closed by scenario events or simulation systems. A closure records its reason and optional scheduled restoration time.

## Behavior
- Closed lines are excluded from public-transport route planning.
- The planner can select an alternative open line if it can still reach the destination by the required deadline.
- Temporary closures reopen automatically when the simulation clock reaches the restoration timestamp.
- Permanent closures remain until an explicit reopening action.
- Closure and restoration emit causal world events.
- Existing active journeys are not automatically cancelled or rerouted; closure affects newly planned journeys.

## Persistence
Transit line closure state, reason and scheduled restoration time are stored on TransitLine. Schema v26 snapshots migrate to v27.

## Limits
Closures are authored. There is no autonomous vehicle breakdown, strike, accident, road blockage propagation, dispatch control, service frequency adjustment, realtime passenger notification or automatic recovery prediction. A closure beginning after a passenger has boarded does not yet affect that active journey.

## Acceptance criteria
- Closed lines cannot be selected for new journeys.
- Alternative open lines remain usable.
- Temporary closures reopen at the configured simulated minute.
- Permanent closures require explicit reopening.
- Reopening an already open line is idempotent.
- Closure state survives save/load.
- Existing snapshots migrate to schema v27.
