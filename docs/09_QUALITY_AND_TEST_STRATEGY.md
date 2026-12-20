# Quality and Test Strategy / Strategia qualità e test

## 1. Quality objectives

The quality ambition is exceptionally high, but “perfect” is not a testable release state. The project therefore measures quality through explicit criteria:
- correct and stable simulation;
- meaningful player freedom;
- autonomous and differentiated NPCs;
- coherent world persistence;
- robust saves;
- stable frame pacing on target devices;
- immersive animation and audio;
- accessible controls and clear UI;
- maintained Italian and English documentation.

## 2. Test layers

### Unit tests
Test pure system logic:
- needs and time progression;
- money, balances and transactions;
- relationship changes;
- access permissions;
- NPC goal selection;
- event causality;
- save schema conversions.

### Integration tests
Test interactions between systems:
- job -> wage -> banking -> rent;
- weather -> travel -> schedule -> NPC decision;
- action -> witness/evidence -> report -> institutional response;
- property ownership -> access -> object persistence;
- relationship event -> memory -> reputation -> future interaction.

### Simulation tests
Run long deterministic simulations with a fixed seed:
- NPC schedules do not collapse into identical loops;
- needs do not create impossible states;
- distant NPC state matches the state after reloading the region;
- economy remains within configured stability ranges;
- events have traceable causes;
- save/load does not duplicate or erase entities.

### Functional tests
Validate player-facing actions:
- enter and exit interiors;
- interact with objects and people;
- switch camera modes;
- travel by available transport;
- complete a work shift;
- form and change relationships;
- trigger and experience world consequences;
- save and restore multiple slots.

### Performance tests
Measure on named reference hardware:
- average FPS and frame-time percentiles;
- CPU and GPU frame time;
- memory usage and peak spikes;
- loading/streaming stalls;
- storage footprint and save time;
- Android temperature and thermal throttling;
- battery/power behaviour where measurable.

For 60 fps, the nominal frame budget is 16.67 ms. Report sustained performance, not a single best frame or a short launch benchmark.

### Compatibility tests
Windows:
- selected graphics drivers and GPU tiers;
- keyboard/mouse and controller;
- aspect ratios and resolution scaling.

Android:
- reference device matrix by SoC/GPU and RAM;
- touch layouts and safe areas;
- app lifecycle, pause/resume and process termination;
- thermal soak and storage constraints.

## 3. Save integrity tests

Must test:
- autosave during ordinary gameplay;
- manual save to multiple slots;
- force-close during save;
- low storage during save;
- corrupted newest snapshot;
- backup restoration;
- migration from prior save schema;
- repeated save/load cycles;
- long-running world with many NPCs and changed objects.

Acceptance: never silently replace the last known-good save with a corrupt or incomplete snapshot.

## 4. NPC autonomy tests

Measure:
- variety of routines across a representative population;
- consistency of work, home and travel schedules;
- reaction to needs, conflicts and opportunities;
- memory of high-impact player interactions;
- regional continuity when unloaded/reloaded;
- performance per active agent and per simulated agent.

NPCs should not all use the same path or repeat identical interaction loops. Random variation alone is insufficient; differences should derive from traits, context and history.

## 5. Causality and event logs

Every significant simulation event should be traceable:
- event identifier;
- timestamp and region;
- initiating cause;
- participating entities;
- preconditions;
- affected systems;
- generated consequences.

This supports debugging, reproducibility and fair player feedback. The game may hide some information from the player, but developers need diagnostic traceability.

## 6. Accessibility and usability

Planned checks:
- remappable controls;
- UI scale and readable typography;
- subtitles and text speed;
- color and contrast options;
- camera sensitivity and motion settings;
- touch target size;
- adjustable difficulty/assistance for selected systems;
- clear indication of relevant interaction affordances.

## 7. Release blockers

A release candidate must not ship with:
- reproducible critical save corruption;
- severe progression blockers;
- high-impact NPC duplication or disappearance;
- major simulation loops that permanently break the world;
- unresolved critical security or privacy issues;
- known severe crashes on supported hardware;
- unlicensed third-party assets;
- undocumented required paid services.

## 8. Repository integrity checks

The reference-simulation CI runs `scripts/validate_project_integrity.py` on both Ubuntu and Windows before the Python test suite. This dependency-free check verifies:
- every numbered design specification exists and is linked exactly once from the README index;
- local Markdown links in the root README, benchmark plan/report, benchmark guide, prototype README and test report resolve inside the repository;
- the benchmark manifest template matches its JSON Schema, and telemetry CSV templates have non-empty, unique headers;
- README links do not point to missing or unindexed numbered documents;
- the kernel, SaveStore and scenario test counts are derived from Python syntax and match the test report;
- the README and prototype README cross-platform test totals match the actual test count and the documented Windows-only case-filesystem skip;
- the CI workflow retains both Linux and Windows runners.

This prevents stale document indexes and copied test-count claims from silently diverging from the repository. The check validates repository consistency; it does not replace the actual test jobs or hardware qualification.
