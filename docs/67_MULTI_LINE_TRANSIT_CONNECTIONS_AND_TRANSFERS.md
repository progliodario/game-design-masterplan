# Multi-Line Transit Connections and Transfers / Collegamenti e cambi tra linee

## Scope
Public transport planning now supports a journey composed of multiple scheduled lines. A time-dependent earliest-arrival search evaluates departures at each stop and reconstructs the ordered journey legs.

## Routing
- The search considers adjacent segments in both directions when the line is bidirectional.
- A passenger can continue on the same line and direction without waiting or paying a second boarding fare.
- Changing line at a shared stop adds a configurable transfer buffer (three minutes by default).
- After the transfer buffer, the planner selects the next valid departure according to the receiving line's headway and weekday calendar.
- The planner minimizes arrival time and uses total fare as a tie-breaker.
- The result contains ordered legs, line IDs, transfer count, waiting time, riding time and total fare.

## Fare settlement
Each new line boarding incurs its line fare. Same-line continuation does not incur another fare. Before beginning a trip, the system verifies that the passenger can afford the complete fare total. If not, no partial payments occur and the simulation clock and passenger location remain unchanged. Successful journeys create one ledger transaction per paid boarding and credit the appropriate operator account.

## Persistence
Transit line definitions are persisted in world snapshots. The route plan is derived at runtime and does not need separate persistence.

## Limits
Passengers must already be located at a route node used as a transit stop. There is no walking to/from stops, walking between platforms, transfer station geometry, minimum connection guarantees, realtime disruption handling, missed connections, integrated fares, day/week passes, fare caps, passenger capacity or crowding. Transfer time is currently a fixed configurable buffer, not a station-specific value.

## Acceptance criteria
- Earliest-arrival planning can combine two or more lines.
- Intermediate-stop schedules and weekday calendars are respected.
- Same-line continuation avoids unnecessary waiting and duplicate fares.
- Line changes include the transfer buffer.
- Each new boarding incurs the correct operator fare.
- Total fare affordability is checked before any payment.
- Ordered legs and transfer count are returned.
