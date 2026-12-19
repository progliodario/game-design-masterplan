

## Arrival-aware NPC schedules / Orari NPC con arrivo e spostamento

Schedules may use `arrival_time`, `destination_id`, optional `travel_mode`, `activity` and optional `work_task_id`. The kernel computes a departure time from the current route's estimated duration. It records journey start, advances the journey one simulated minute at a time, and changes the NPC's location only on arrival. A work task linked to the schedule starts automatically on arrival only if it belongs to that NPC and is already accepted or preparing.

If the route does not exist, the departure window was missed, the NPC has no location, or another journey prevents the commitment, the schedule is recorded as missed with a reason. Active journeys survive snapshot round-trips. The simulation clock advances only through the normal world tick; scheduled travel does not recursively advance time.

Limitations: route durations are fixed, no traffic/weather disruption or mid-journey rerouting is modeled, and arrival deadlines that require departure on the previous calendar day are not yet supported. Schema v4 persists active journeys and migrates schema v2/v3 snapshots.
