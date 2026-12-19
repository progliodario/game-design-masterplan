# Transport, Weather and Environment / Trasporti, meteo e ambiente

**Status:** PROPOSED — mobility and environmental simulation design.

## 1. Transport design goals

Movement should be a meaningful part of life, but not a constant time tax. Walking, private transport and public transport should have different costs, flexibility, access and social effects. The exact vehicle catalogue is expanded after the vertical slice.

## 2. Transport modes

Long-term categories:
- walking and running;
- bicycles and micromobility;
- cars and motorcycles;
- buses and coaches;
- trams and urban rail;
- regional and long-distance rail;
- taxis and ride services;
- commercial delivery and freight;
- boats and aircraft where geography supports them.

Each mode is data-driven and can be deferred by region. The first slice needs reliable pedestrian movement and one additional mode only if performance and scope permit.

## 3. Journey model

A route evaluation may consider:
- distance and travel time;
- road/path availability;
- mode and transfer requirements;
- cost and fare;
- traffic or congestion abstraction;
- opening hours and service frequency;
- weather and surface conditions;
- accessibility constraints;
- safety and current events.

NPCs must plan journeys using information available to them, not hidden global knowledge. Missed connections or delays should produce rescheduling rather than teleportation.

## 4. Vehicle ownership and use

Vehicle data may include ownership, access, condition, fuel/charge, maintenance, storage, insurance/registration where modeled, occupants and cargo. Vehicle operation needs controls appropriate to the platform. Detailed driving simulation must be balanced against the broader life-simulation focus.

## 5. Public transport

Transit networks require:
- stops and stations;
- routes and timetables;
- service frequency;
- fares and payment;
- capacity abstraction;
- delays and disruptions;
- accessibility information.

Distant passenger flows can be aggregated. Nearby vehicles and passengers receive higher fidelity.

## 6. Weather model

Weather is regional and time-varying. It can include temperature, precipitation, wind, cloud cover, visibility and severe conditions. Use bounded fronts, local modifiers and seeded variation rather than attempting a full global atmospheric simulation.

Weather should affect only meaningful systems:
- visibility and lighting;
- surface wetness/snow;
- travel comfort and risk;
- clothing suitability;
- outdoor activities;
- selected NPC schedule decisions;
- environmental audio and ambience.

## 7. Seasons and climate

Seasonal variation and climate zones are long-term world features. A region's climate profile defines plausible ranges and patterns. Weather events must be consistent with geography and season; avoid arbitrary snow in climates where it is implausible unless a rare extreme event is explicitly modeled.

## 8. Environmental audio and acoustics

Outdoor ambience depends on time, weather, traffic, vegetation and activity. Interiors use room profiles, occlusion and transitions. Audio should respond to portals, distance and material surfaces without requiring every distant source to be individually active.

## 9. Accessibility and comfort

Provide options for:
- reduced camera shake;
- simplified driving assistance;
- route guidance;
- reduced motion;
- clear transit UI;
- subtitle and audio cue alternatives;
- optional fast travel only if the final design supports it.

## 10. Acceptance tests

- NPC journeys respect travel time and route connectivity;
- weather transitions are continuous and regionally plausible;
- rain/snow affect only intended systems;
- public transport schedules and fares are consistent;
- vehicle ownership and access survive save/load;
- environmental audio changes at indoor/outdoor boundaries;
- long simulations do not produce impossible weather or route states.
