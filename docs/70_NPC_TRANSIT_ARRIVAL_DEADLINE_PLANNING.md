# Arrival-Deadline Transit Planning for NPCs / Pianificazione dei mezzi pubblici in base all'orario di arrivo

## Scope
An NPC schedule may specify an `arrival_time`, destination and `travel_mode: "transit"`. The simulation searches for the latest departure minute from which the current transit network can still reach the destination by the deadline.

## Planning method
- Candidate departure times are evaluated against the current scheduled transit network.
- Each candidate plan includes first-mile walking, waiting for service, riding, transfers and last-mile walking.
- The planner uses a bounded search over the interval from the current world time to the arrival deadline and selects the latest feasible minute.
- At the selected departure minute, the NPC begins the journey using the precomputed plan.
- If no itinerary can arrive by the deadline, the schedule is marked missed at the deadline.
- The world clock is restored after each hypothetical planning evaluation; planning does not itself advance time or collect fares.

## Persistence and execution
When the NPC begins the commute, the full multimodal plan, remaining duration, line IDs and fare transaction references are stored in the active journey. Normal minute-by-minute journey progression completes the trip and updates the NPC's location.

## Limits
The search assumes a FIFO-style transit network and evaluates authored timetables. Future weather transitions, dynamic service disruptions, missed connections, real-time vehicle positions and adaptive departure decisions can make the current estimate stale. Automatic selection among walking, cycling, driving and transit modes is not implemented.

## Acceptance criteria
- A transit commute with an arrival deadline finds the latest feasible departure.
- First-mile and last-mile walking are included in feasibility.
- Transfers, waits and rides contribute to total journey time.
- The NPC does not depart before the selected latest feasible minute.
- The NPC arrives no later than the deadline when a feasible itinerary exists.
- If no service can meet the deadline, an explicit missed-schedule event is emitted.
- Hypothetical route planning does not mutate the world clock or charge fares.
