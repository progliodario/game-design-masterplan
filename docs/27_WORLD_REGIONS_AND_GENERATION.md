# World Regions and Generation / Regioni e generazione del mondo

**Status:** PROPOSED — large-world structure and controlled procedural expansion.

## 1. World structure

The final world is intended to be very large and Earth-inspired. Production should use a hierarchy:
- world;
- macro-region;
- region;
- district/settlement;
- neighbourhood;
- block;
- parcel/building;
- interior/room.

This hierarchy supports streaming, navigation, simulation LOD and content ownership. The final geography, dimensions and real-world inspiration remain open.

## 2. Region profiles

Each region definition may include:
- climate and seasonal profile;
- terrain and elevation;
- settlement density;
- road and transit network;
- land-use mix;
- building archetypes;
- population and household distributions;
- local economy and service coverage;
- language/cultural content where authored;
- environmental constraints;
- regional simulation rules.

Avoid treating broad cultural or demographic categories as deterministic behaviour templates.

## 3. Authored versus generated content

Use handcrafted content for:
- landmarks and major public spaces;
- important buildings;
- high-impact named NPCs;
- critical navigation routes;
- signature neighbourhood layouts;
- curated activities and events.

Use procedural or modular generation for:
- non-critical building variants;
- room/furniture arrangements;
- background population profiles;
- schedules and routine variations;
- local demand fluctuations;
- weather variation within regional constraints;
- minor events and service demand.

Generated content must be reviewable, reproducible and removable.

## 4. Street and block generation

A block generator should consider:
- road hierarchy and connectivity;
- pedestrian permeability;
- parcel sizes and setbacks;
- building frontage and entrances;
- land use and service access;
- emergency and service routes;
- transit proximity;
- terrain and drainage constraints.

Do not generate isolated buildings without functional street access. Navigation and access checks are part of generation validation.

## 5. Building generation

A generated building must pass:
- structural footprint validity;
- room connectivity;
- stair/elevator access where required;
- door and corridor clearance;
- navigation mesh/path validation;
- plausible utility/service connections;
- collision and visibility checks;
- performance and memory limits.

Use curated archetypes and grammar rules before attempting free-form generation.

## 6. Population generation

Population generation should create coherent households, employment, schedules and social links. Do not generate each field independently if that creates impossible lives. Generate a household/person context, then validate:
- home and workplace reachability;
- plausible schedules;
- age/life-stage constraints;
- resource and income consistency;
- relationship graph validity;
- service access and travel costs.

Population distributions are design inputs, not claims about real-world groups.

## 7. Determinism and versioning

Every procedural generator needs:
- version;
- input configuration;
- seed;
- validation results;
- content dependencies;
- migration/compatibility policy.

A save must not silently regenerate a different city because a generator changed. Store stable generated identifiers and necessary state overlays. Generator updates apply only through explicit migration or newly created worlds.

## 8. World streaming

Streaming cells should be sized by content density, travel speed and memory budget. Test:
- walking across boundaries;
- vehicle traversal at speed;
- fast camera movement;
- interior entry/exit;
- repeated region transitions;
- NPCs crossing region boundaries;
- save/load while near a boundary.

## 9. Acceptance tests

- generated road networks remain connected;
- buildings pass room/navigation validation;
- generated NPCs have coherent home/work/schedule data;
- a saved world remains stable across sessions;
- streaming does not duplicate or lose persistent entities;
- procedural seeds reproduce expected results;
- invalid generation is rejected or repaired with documented fallback.
