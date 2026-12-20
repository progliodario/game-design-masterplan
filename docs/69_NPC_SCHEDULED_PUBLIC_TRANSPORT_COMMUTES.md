# NPC Scheduled Public Transport Commutes / Spostamenti programmati degli NPC con trasporto pubblico

## Scope
An NPC schedule item may specify a departure time, destination and `travel_mode: "transit"`. At the scheduled minute, the NPC plans a route using public transport lines and first/last-mile walking access.

## Journey lifecycle
- The schedule triggers at its authored departure time.
- The planner computes the next feasible multimodal transit itinerary.
- The NPC's full fare total is checked before any fare is collected.
- Each paid boarding is transferred to its operator account.
- The itinerary, line IDs, fare total, transaction IDs and remaining duration are stored in the NPC's active journey.
- The world clock advances the active journey minute by minute.
- At arrival, the NPC's location is updated, the schedule key is completed and the normal arrival event is emitted.
- A linked accepted/preparing work task can start through the existing scheduled-arrival workflow.

## Failure behavior
An NPC already occupied by another activity/journey, without sufficient fare, or without a feasible transit itinerary is marked as having missed the scheduled commitment. No partial fare is collected when the total fare is unaffordable.

## Persistence
Active transit journey data is stored in the person's active journey field and survives JSON snapshot round-trips. Transit line definitions are persisted in schema v26.

## Limits
Transit commutes support both explicit departure-time schedules and arrival deadlines. For an arrival deadline, the planner searches for the latest feasible departure minute using the scheduled transit itinerary, including first/last-mile walking and waiting. It does not automatically select among walking/biking/driving/transit modes or adapt an NPC's schedule after missed connections or unplanned service disruptions. Authored line closures are respected when the itinerary is planned. The NPC remains at its origin until the simulated journey completes; intermediate platform/vehicle position is not yet rendered.

## Acceptance criteria
- A scheduled NPC can begin a transit commute at the specified departure minute.
- Boarding fares are charged before the journey begins and cannot partially fail.
- The active journey progresses with world time.
- The NPC reaches the destination and completes the schedule key.
- Active transit journeys survive save/load.
- Insufficient fare and unavailable routes produce explicit missed-schedule events.
- Existing scheduled work-task start behavior remains available on arrival.
