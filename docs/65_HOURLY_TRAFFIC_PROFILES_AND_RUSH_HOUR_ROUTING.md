# Hourly Traffic Profiles and Rush-Hour Routing / Profili orari del traffico e percorsi nelle ore di punta

## Scope
Route edges can define hourly car-traffic multipliers. The route planner applies the profile at the current simulation-clock hour, combining it with the existing weather factor.

## Data model
- `traffic_by_hour_permille` is an optional map on each RouteEdge.
- Keys are strings from `"0"` to `"23"`.
- Values are integer permille factors from 100 to 5000.
- 1000 means free-flow/base travel time.
- 1500 means 1.5 times the edge's base car travel time.
- Missing hours default to 1000.

## Routing behavior
- Profiles affect car mode only; walking and cycling retain their own travel-time rules.
- Weather and traffic multipliers compose before the edge's travel time is rounded up to whole simulated minutes.
- The shortest-time pathfinder therefore can choose a different road at rush hour.
- The sample district models heavier morning and evening traffic on residential-to-market roads.
- Profiles are static authored curves, not live traffic measurements.

## Persistence
Traffic profiles are stored as part of each route edge. Schema v24 snapshots migrate to v25 with empty profiles, preserving the previous free-flow behavior.

## Limits
There is no vehicle-agent traffic flow, road capacity, queue formation, intersection or signal logic, traffic collision generation, bus/taxi timetable, public-transport network, parking search, lane-level behavior, or mid-trip replanning. Traffic values are currently deterministic tuning inputs.

## Acceptance criteria
- A configured rush-hour profile increases car travel time at the matching hour.
- Different hours can have different travel-time multipliers.
- Walking and cycling are not affected by car congestion profiles.
- Traffic and weather penalties compose deterministically.
- Empty profiles preserve base route times.
- Invalid hours and factors are rejected.
- Profiles survive save/load and older schema snapshots migrate.
