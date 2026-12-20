# Roadmap / Piano di sviluppo

The roadmap is phase-gated. Dates are intentionally omitted until the hardware, available development capacity and content scope are known.

## Phase 0 — Discovery and project definition
**Status:** IN PROGRESS

Deliverables:
- initial vision and owner preferences recorded;
- question inventory and open decisions;
- requirements register;
- decision log;
- content principles;
- initial technical recommendation.

Exit criteria:
- enough answers to scope a technical prototype;
- all foundational unknowns marked OPEN or assigned a default proposal;
- owner agrees that the first vertical slice is a proof of feasibility, not the final world.

## Phase 1 — Technical spike
**Status:** PROPOSED

Tasks:
- install and configure the candidate engine;
- validate Windows and Android build pipelines;
- create a small outdoor environment and several interiors;
- measure graphics quality and frame time;
- implement save/load of a small persistent state;
- test NPC simulation tiers;
- measure thermal performance on Android.

Exit criteria:
- benchmark report following docs/73, with exact engine/toolchain versions, device specifications, frame-time percentiles, memory, streaming, simulation, persistence, thermal results, build artifacts and known limitations;
- engine decision APPROVED or alternative benchmark selected.

## Phase 2 — Core prototype
**Status:** PROPOSED

Features:
- character controller and camera switching;
- interaction framework;
- time/calendar;
- day/night and weather;
- a small number of autonomous NPCs;
- needs, routine and simple relationships;
- basic property access;
- save/load;
- input on Windows and Android.

Exit criteria:
- a player can live through a short in-game day, interact with NPCs and the environment, and return after save/load without state loss.

## Phase 3 — Vertical slice
**Status:** PROPOSED

Build one dense, coherent district with:
- public and private buildings;
- several indoor locations;
- homes, services and workplaces;
- persistent named NPCs and background population;
- work/income and basic expenses;
- relationships and reputation;
- at least two transport options;
- weather, lighting and audio;
- meaningful legal and social consequences;
- robust autosave and multiple manual slots.

Exit criteria:
- the slice demonstrates the intended design pillars and runs on both target platforms at agreed quality profiles.

## Phase 4 — Simulation expansion
**Status:** PROPOSED

Add system families incrementally:
- education and skills;
- more professions and businesses;
- advanced economy and property;
- richer relationships, family and life stages;
- health and care;
- broader transport;
- legal institutions and investigations;
- broader leisure activities;
- advanced environment and seasons.

Each system must have requirements, acceptance criteria, automated tests where appropriate and performance budgets.

## Phase 5 — World expansion
**Status:** PROPOSED

Add regions and environment types through authored and procedural workflows. Expand interiors, population, transport networks and local economies only after regional streaming and simulation persistence are proven.

## Phase 6 — Alpha
**Status:** PROPOSED

All core systems integrated. Content may still be incomplete. Focus on feature completeness, cross-system causality, save migration and performance budgets.

## Phase 7 — Beta
**Status:** PROPOSED

Feature freeze. Focus on stability, regression, accessibility, localization, device compatibility and balance.

## Phase 8 — Release candidate
**Status:** PROPOSED

Release gates:
- no known critical save corruption or progression blockers;
- target-device performance validated;
- privacy, security and platform checks completed;
- all included content licensed and documented;
- Italian and English documentation synchronized;
- backup and recovery process verified.

## Scope protection

- Do not build the entire world before the core systems work.
- Do not implement multiplayer before the single-player simulation is reliable.
- Do not add a system only because it sounds realistic; it must improve the experience and fit the performance budget.
- Do not treat generated content as finished content until it passes quality tests.
- Do not promise dates or frame rates without measured evidence.
