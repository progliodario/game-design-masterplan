# Road Closures and Dynamic Route Availability / Chiusure stradali e percorsi dinamici

## Scope
Route edges can be closed and reopened during the simulation. A closure records a reason and can be permanent or scheduled to end after a number of simulated minutes.

## Behavior
- Closed edges are excluded from route graph pathfinding.
- If an alternate path exists, shortest-time routing chooses among the remaining open edges.
- If no open path exists, route search fails explicitly.
- Temporary closures reopen automatically when the world clock reaches their reopening timestamp.
- Permanent closures remain active until an explicit reopening call.
- Closure and reopening actions emit causal world events.

## Persistence
Closed state, reason and scheduled reopening timestamp are stored on RouteEdge and survive snapshots. Schema v22 snapshots migrate to v23.

## Limits
Closures are currently authored by scenario or simulation events. There is no autonomous accident generation, roadworks schedule, police blockade, flooding model, traffic congestion, lane-level routing, live navigation or mid-journey rerouting. A journey chooses a route when it begins; a closure occurring during travel does not yet reroute the active journey.

## Acceptance criteria
- Closed edges are never selected by pathfinding.
- Alternative routes are selected when available.
- No-route conditions are explicit.
- Temporary closures reopen at the correct simulated minute.
- Permanent closures require manual reopening.
- Closure state survives save/load.
- Reopening an already open edge is idempotent.
