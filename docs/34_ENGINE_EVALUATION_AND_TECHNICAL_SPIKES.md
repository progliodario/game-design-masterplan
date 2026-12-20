# Engine Evaluation and Technical Spikes / Valutazione del motore e prove tecniche

**Status:** PROPOSED — decision gate; no engine selected yet.

## Candidates
- Unreal Engine 5.x: leading candidate for high-fidelity 3D, world partitioning and tooling.
- Godot 4.x: alternative for a leaner open-source workflow and custom simulation architecture.
- Other engines are considered only if a concrete requirement is unmet.

Version-specific features, licensing and platform support must be checked against official documentation at selection time. Use the repeatable workload, device matrix, measurement schema and PASS/FAIL/UNMEASURED gate in [docs/73 — Engine Benchmark Execution Plan](73_ENGINE_BENCHMARK_EXECUTION_PLAN.md); do not rely on informal side-by-side impressions.

## Required proof
Build equivalent small test scenes where practical: a compact streamed outdoor block, one enterable interior, player interaction, a small group of moving NPCs, persistent state change and save/load, and an Android package.

## Evaluation dimensions
Windows and Android frame-time; sustained Android thermal behaviour; streaming hitches; character/animation pipeline; data-driven simulation integration; save/load reliability; debugging/profiling; reproducible builds; licensing/cost; and time to implement the same vertical-slice task.

## Hard gates
Reject or defer a candidate if Android deployment is not viable, save/load cannot be implemented reliably, representative performance is inadequate, required paid services violate the zero-spend constraint, or builds are not reproducible.

## Decision rule
Do not lock Unreal Engine solely because it is the leading proposal. Do not choose Godot solely because it is open source. The vertical-slice benchmark decides. A final decision requires comparative report, benchmark captures, build artifacts, licensing review and an explicit decision-log entry. The minimum evidence structure and repeat-run protocol are defined in docs/73. Results must stay UNMEASURED until captured on real packaged builds.
