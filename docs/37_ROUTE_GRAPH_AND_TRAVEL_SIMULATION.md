# Route Graph and Travel Simulation / Grafo dei percorsi e simulazione degli spostamenti

**Status:** IMPLEMENTED IN REFERENCE PROTOTYPE — limited graph model.

## 1. Graph representation
The prototype represents a district as stable route nodes and connecting edges. Nodes can represent homes, businesses, workplaces, transit points or public places. Edges define distance, travel time, supported modes and directionality.

## 2. Route selection
A deterministic shortest-time search chooses a path for a requested mode. Unsupported modes cannot use an edge. Equal-cost path tie-breaking is stable through sorted neighbour identifiers.

## 3. Travel execution
A person must have a known starting node. A completed journey advances world time by the route duration, updates the person's location and emits a causal travel event. Schedules and needs therefore continue to advance during a journey.

## 4. Current limitations
The graph does not yet model traffic, timetable departures, transfers, fare calculation, accessibility, weather penalties, vehicle ownership, congestion or route disruptions. Edge time values are authored test data, not a city-wide transport model.

## 5. Next extensions
- route costs for walking, cycling, car and transit;
- time-dependent edge availability;
- route closures and detours;
- transit stops and service schedules;
- accessibility constraints;
- travel events that interrupt NPC plans;
- spatial integration with building entrances.

## 6. Acceptance tests
- shortest-time route is selected;
- mode restrictions are respected;
- unreachable destinations fail cleanly;
- travel updates location and world time;
- route graph and person location survive snapshot restore;
- deterministic input produces deterministic path selection.


## Motor vehicle travel

The route kernel now supports owned/shared fuel-powered vehicles. A vehicle uses car-mode route edges, consumes fuel based on route distance and its configured consumption rate, and moves with the driver. Driver access can be granted to named people or to all members of a household-owned vehicle. Refueling purchases use the shared financial ledger and credit a fuel provider. Weather changes drive time through the route planner; fuel consumption is based on distance.


## Dynamic route closures

Route edges can now be closed for an authored reason, either indefinitely or for a configured simulated duration. Closed edges are excluded from shortest-time pathfinding, so journeys use an alternate route when one exists. Temporary closures reopen automatically at their scheduled time; permanent closures require an explicit reopening event. Closure state survives JSON save/load. This is a deterministic incident/roadworks primitive, not a traffic simulation.


## Hourly traffic profiles

Each route edge may define an optional hourly traffic profile for car travel. Keys are local simulation-clock hours ("0" through "23"); values are integer permille multipliers, with 1000 representing free-flow conditions. A value of 1500 increases the edge's base car travel time by 50 percent at that hour. Profiles affect car route planning only, compose with weather penalties and are persisted in snapshots. An empty profile preserves the authored base travel time. The demo district includes morning and evening rush-hour profiles on its residential-to-market roads.

This is a deterministic authored congestion approximation. It does not simulate individual vehicles, traffic queues, intersections, signals, accidents, public transport, lane changes or congestion emerging from population density. Route choice uses the traffic profile at departure/planning time; an active journey is not yet rerouted when the hour changes.


## Scheduled public transport

The reference kernel now supports authored public transport lines with ordered stops, segment ride times, operating weekdays, first/last terminal departures, headway and fare. The timetable accounts for the time offset required for a vehicle to reach intermediate stops. A passenger already located at a stop can plan and take a direct journey on a single line; the world clock advances through waiting and riding, and the fare is transferred to the operator account. Lines can be bidirectional or one-way and are persisted in schema v26.

The demo district includes a bus connecting the second residence, market and workshop. This is a fixed timetable primitive, not a complete public-transport network: transfers, walking to/from stops, capacity, crowding, vehicle positions, service disruptions and real-time arrivals remain future work.
