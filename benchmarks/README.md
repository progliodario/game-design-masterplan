# Engine benchmarks

This directory stores measured benchmark evidence only. Do not use it for speculative FPS estimates, marketing claims, or unverified engine comparisons.

Follow `docs/73_ENGINE_BENCHMARK_EXECUTION_PLAN.md` before running a benchmark. No engine is selected by this process.

## Directory layout

```text
benchmarks/
  README.md
  REPORT_TEMPLATE.md
  <engine-id>/
    YYYY-MM-DD/
      <run-id>/
        report.md
        manifest.json
        raw/
        captures/
```

Use stable engine identifiers such as `unreal` or `godot`; folder names are not endorsements.

## Reusable capture templates

- `templates/manifest.template.json` records the exact build, source, sanitized device, workload and evidence metadata. Validate its structure against `templates/manifest.schema.json`. Replace placeholders and keep `privacy_reviewed` false until the manifest has been checked.
- `templates/manifest.schema.json` is the JSON Schema contract for manifests (draft 2020-12); it rejects unknown fields, malformed hashes and invalid numeric ranges.
- `templates/frame-times.csv` records per-frame timing and CPU/GPU timings.
- `templates/memory.csv` records process and graphics memory samples.
- `templates/simulation.csv` separates logical NPC counts from rendered actors and records simulation/decision costs.
- `templates/android-thermal.csv` records thermal state, clocks, frame-time, memory and battery/power observations.

The CSV files contain headers only; they are schemas for future measurements, not benchmark results.

## Evidence procedure

1. Copy `REPORT_TEMPLATE.md` to the run folder as `report.md`.
2. Record exact engine, SDK, plugin, build, commit, and device identifiers.
3. Fix the workload, seed, NPC population, player route, and duration across comparable candidates.
4. Preserve raw CSV/JSON traces and link to approved artifact storage for large captures.
5. Mark every gate PASS, FAIL, UNMEASURED, or NOT EQUIVALENT. Missing evidence is never PASS.
6. Retain failed runs and reruns; explain exclusions instead of silently replacing results.
7. Record official source URLs and access dates for licensing and platform-support claims.

## Privacy and repository hygiene

- Do not commit binaries, secrets, signing keys, tokens, account IDs, serial numbers, MAC addresses, private paths, or personal device-owner details.
- Record sanitized device models, public hardware configuration, OS build, driver, and graphics API.
- Store artifact hashes even when the artifact itself is hosted elsewhere.
- Use only assets with documented redistribution rights.
- An editor preview or Linux simulation is not physical Windows/Android qualification.

## Current state

**No engine benchmark result is recorded.** Candidates remain proposals until equivalent packaged builds are measured on the target profiles in docs/15 using the workload in docs/73.
