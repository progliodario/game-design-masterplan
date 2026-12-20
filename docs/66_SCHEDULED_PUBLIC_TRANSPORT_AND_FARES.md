# Scheduled Public Transport and Fares / Trasporto pubblico programmato e tariffe

## Scope
The reference simulation supports authored public transport lines. Supported service modes are bus, tram, metro, train and ferry. A line defines ordered stops, ride duration between consecutive stops, service weekdays, first/last departure at the terminal, headway, fare and operator account.

## Timetable model
- A departure is scheduled at the terminal every configured headway interval.
- Intermediate-stop departure times include the cumulative ride-time offset from the terminal.
- Reverse-direction service uses the opposite terminal as its schedule anchor when the line is bidirectional.
- The planner selects the next available departure on a direct line between the passenger's current stop and destination.
- Waiting time and ride time are reported separately and advance the simulation clock together.
- Weekday service calendars are evaluated using the world's timezone-aware clock.

## Fares and operators
A positive fare is charged to the passenger and credited to the configured operator account through the shared transaction ledger. If the passenger cannot afford the fare, the journey does not begin and the clock/location remain unchanged. Zero-fare services do not create a transaction.

## Demo district
The sample district includes a bus line from the second residence to the market and workshop, with a fixed 15-minute headway and a fare of 150 cents. The bus operator is a business in the local economy.

## Persistence
Transit line definitions are stored in the world snapshot. Schema v25 snapshots migrate to v26 with no transit lines, preserving prior worlds.

## Limits
Only direct single-line journeys are currently planned. There are no transfers, integrated tickets, passes, fare caps, walking access/egress to stops, passenger capacity, crowding, vehicle fleet positions, realtime arrivals, service disruption, missed connections, accessibility constraints or line-specific traffic delay. The timetable is deterministic and authored.

## Acceptance criteria
- Only configured service weekdays produce departures.
- Headways and intermediate-stop offsets produce correct departure times.
- Bidirectional and one-way line directions are respected.
- Waiting and riding advance the world clock correctly.
- Fares transfer to the operator account.
- Insufficient fare prevents departure without advancing time.
- Transit lines survive snapshot restoration.
- Older snapshots migrate to schema v26.


## Multi-line connections and transfers

The planner now searches across multiple lines using a time-dependent earliest-arrival search. It can remain aboard the same line across consecutive segments without paying again, or transfer to another line at a shared stop. A fixed configurable transfer buffer (three minutes by default) is added before searching the next departure. Each new boarding incurs that line's fare; total affordability is checked before any fare is collected, so an unaffordable multi-leg trip leaves balances and world time unchanged. The journey result exposes ordered legs, line IDs, transfer count, total wait/ride time and payment transaction IDs.

Passengers may walk to the first stop and from the final stop using the pedestrian route graph. Transfers still require a shared stop node. The model does not yet include walking between separate platforms, station layout, accessibility, fare integration, missed connections caused by disruptions or capacity.


## NPC scheduled commutes

NPC schedules can now contain a departure-time entry with `travel_mode: "transit"` and a destination. At that time the NPC plans a multimodal transit journey, pays all boarding fares atomically, and stores the complete plan in its active journey. The journey advances with the world clock and moves the NPC to the destination on arrival. The same completion path can start a linked accepted/preparing work task. Active transit journeys and their fare transaction references survive snapshots. The same planner also supports arrival deadlines by searching for the latest feasible departure minute. Authored line closures are respected during route planning.


## Service closures and restoration

A public-transport line can be closed for an authored reason, either indefinitely or for a configured number of simulated minutes. Closed lines are excluded from route planning. Temporary closures reopen automatically when the world clock reaches their scheduled restoration time; permanent closures require an explicit reopening action. Closure state survives snapshots in schema v27. This is an authored service-disruption control, not an autonomous incident or realtime operations system.
