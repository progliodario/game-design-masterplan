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
