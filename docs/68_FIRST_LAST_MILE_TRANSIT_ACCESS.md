# First- and Last-Mile Walking Access to Transit / Accesso pedonale al trasporto pubblico

## Scope
Public transport journeys can begin and end away from a transit stop. The planner uses the pedestrian route graph to reach candidate boarding stops and to walk from a selected alighting stop to the final destination.

## Planning behavior
- Candidate boarding stops are collected from the selected transit lines.
- A walking route from the person's current location to each candidate stop is evaluated.
- Access paths that pass through the final destination are excluded; the planner must not walk through the destination merely to board a vehicle and return.
- Each reachable stop becomes a candidate time-dependent transit search state at the time the walk finishes.
- At each transit stop reached during the journey, the planner evaluates a walking route to the final destination.
- The earliest-arrival transit-plus-walking plan is selected, with total fare as a tie-breaker.
- Access and egress walking durations are included in total journey time and returned separately as walking minutes.
- Fare settlement applies only to transit boardings; walking legs are free.

## Integration
Access and egress use the same route graph as ordinary pedestrian travel. Closed pedestrian edges and weather-adjusted walking times therefore affect whether a stop can be reached. The passenger's location updates to the final destination after the complete multimodal journey.

## Limits
Walking access and egress use current route-graph costs and current weather at planning time. The system does not yet model station entrances, platform changes, indoor navigation, accessibility, stairs, elevators, sidewalk capacity or separate walking time between platforms. It also does not support parking-and-ride or bicycle access.

## Acceptance criteria
- A person can walk from a non-stop origin to a transit stop.
- A person can walk from the alighting stop to a non-stop destination.
- Access, waiting, riding, transfer and egress time are included in the journey total.
- The planner rejects journeys when no walking access or egress exists.
- It does not choose an access path that passes through the final destination.
- Fare transactions apply only to transit legs.
