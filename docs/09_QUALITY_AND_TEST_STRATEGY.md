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

The repository has two complementary GitHub Actions workflows:

- `.github/workflows/reference-simulation-tests.yml` runs on pushes to `main`, pull requests, manual dispatch and a weekly schedule. It uses a 2 × 5 compatibility matrix (Ubuntu/Windows × CPython 3.11–3.15), compiles all project Python sources, runs the dependency-free integrity validator, executes the full reference-simulation suite and smoke-tests the deterministic district. It uses read-only repository permissions, bounded job timeouts, concurrency cancellation, and checkout/setup-python actions pinned to verified full commit SHAs and Node 24-compatible releases.
- `.github/workflows/codeql.yml` runs on pushes to `main`, same-repository pull requests, manual dispatch and a weekly schedule. It analyzes Python and GitHub Actions with the supported CodeQL Action v4. Only that job receives `security-events: write`; top-level permissions remain read-only, fork-originated PRs are excluded from the write-enabled analysis, and checkout credentials are not persisted.

The integrity validator checks the required triggers, matrix, least-privilege permissions, action versions, concurrency, timeouts, compile/test/demo steps, CodeQL languages and fork guard against the actual workflow files and machine-readable state. It also verifies:
- every numbered design specification exists and is linked exactly once from the README index;
- local Markdown links in the root README, continuation handoff, benchmark plan/report, benchmark guide, prototype README and test report resolve inside the repository;
- the benchmark manifest template matches its JSON Schema, and telemetry CSV templates have non-empty, unique headers;
- the kernel, SaveStore and scenario test counts are derived from Python syntax and match the test report;
- cross-platform test totals match the actual count and the documented Windows-only case-filesystem skip.
- repository hygiene rules exclude interpreter caches, virtual environments, coverage reports, generated build outputs and OS metadata; `.gitattributes` normalizes source/config/document line endings across Windows and Linux;
- the validator explicitly detects newly added test modules that have not yet been included in the documented test-category registry.

Python 3.10 was removed from the current test matrix because it reached end of life on 2026-10-01. The prototype's minimum recommended runtime is now Python 3.11. Automatic dependency-update PR workflows are deliberately not enabled because the repository's operating policy requires direct commits to `main` and no automatic PRs.

These checks reduce drift and catch compatibility regressions, but a successful CI/CodeQL run does not mean the scan has no alerts and does not replace manual alert triage, hardware qualification, or packaged-game testing.
