# Engine Evaluation and Technical Spikes / Valutazione del motore e prove tecniche

**Status:** Godot 4.8-stable Standard/GDScript is PROVISIONALLY SELECTED under DEC-047 for the production bootstrap; comparative Windows/Android benchmark and final platform qualification remain OPEN.

## Candidates
- **Godot 4.8-stable Standard/GDScript:** provisional choice for the initial production project; MIT licensing, supported Windows/Android workflow, no engine royalty and guided Android SDK setup in 4.8.
- **Unreal Engine 5.9:** retained as the high-end alternative for mature large-world, animation and content tooling; licensing includes a 5% royalty on eligible lifetime gross product revenue above USD 1 million.
- The first project uses Godot's Mobile renderer as a common initial Windows/Android baseline. This is a technical starting point, not measured evidence that Godot outperforms Unreal or meets the visual/performance targets.
- Other engines are considered only if a concrete requirement is unmet.

Version-specific features, licensing and platform support must be checked against official documentation at selection time. Use the repeatable workload, device matrix, measurement schema and PASS/FAIL/UNMEASURED gate in [docs/73 — Engine Benchmark Execution Plan](73_ENGINE_BENCHMARK_EXECUTION_PLAN.md); do not rely on informal side-by-side impressions.

## Required proof
Build equivalent small test scenes where practical: a compact streamed outdoor block, one enterable interior, player interaction, a small group of moving NPCs, persistent state change and save/load, and an Android package.

## Evaluation dimensions
Windows and Android frame-time; sustained Android thermal behaviour; streaming hitches; character/animation pipeline; data-driven simulation integration; save/load reliability; debugging/profiling; reproducible builds; licensing/cost; and time to implement the same vertical-slice task.

## Hard gates
Reject or defer a candidate if Android deployment is not viable, save/load cannot be implemented reliably, representative performance is inadequate, required paid services violate the zero-spend constraint, or builds are not reproducible.

## Decision rule
Do not treat this provisional choice as proof that Godot is faster or visually superior. DEC-047 records the reversible bootstrap selection under DEC-038. A final platform/engine qualification still requires comparative report, benchmark captures, reproducible packaged builds, licensing review and physical Windows/Android evidence. The minimum evidence structure and repeat-run protocol are defined in docs/73. Results must stay UNMEASURED until captured on real packaged builds.


## Provisional decision DEC-047 — 2026-12-24

Godot 4.8-stable Standard/GDScript has been provisionally selected under DEC-038. The selection authorizes the real production project and first playable prototype, not final engine qualification or a claim that the engine is faster or visually superior.

The decision uses current official release, platform-export and license evidence. Godot 4.8 is stable (10 December 2026), is MIT-licensed, supports Windows and Android exports, and documents guided Android/Java SDK setup on desktop platforms. GDScript is chosen instead of C# because Android export support for C# is still documented as experimental. Unreal remains viable and may be preferable for later high-end world-building/content needs, but introduces higher production/tooling complexity and its current game license applies a 5% royalty to eligible lifetime gross product revenue above USD 1 million.

**Still UNMEASURED:** comparative Windows/Android build reproducibility, frame-time distributions, memory, NPC simulation cost, region streaming, animation workflow, save/load durability, sustained Android thermal behaviour and target-device compatibility. The choice must be reconsidered if a comparable packaged workload reveals a material blocker. The current Godot project uses original procedural primitives and no paid plugins/assets.

Official sources checked 2026-12-24:
- https://godotengine.org/download/archive/4.8-stable/
- https://godotengine.org/license/
- https://docs.godotengine.org/en/4.8/tutorials/export/exporting_for_android.html
- https://docs.godotengine.org/en/4.8/tutorials/export/exporting_for_windows.html
- https://www.unrealengine.com/license
