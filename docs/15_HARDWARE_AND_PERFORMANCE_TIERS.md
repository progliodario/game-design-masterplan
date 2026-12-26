# Hardware Tiers and Performance Budgets / Fasce hardware e budget prestazionali

**Status:** PROPOSED — generic targets, not tied to the owner's personal computer.  
**Important:** these are planning profiles. They are not verified compatibility claims until real devices are tested.

## 1. Windows target tiers

| Tier | Planning profile | Intended experience |
|---|---|---|
| Minimum | 4–6 modern CPU cores; 16 GB RAM; dedicated GPU with 6 GB VRAM or a tested equivalent; SSD; Windows 10/11 64-bit | 1080p low/medium settings, reduced crowd and shadow range; 30 fps target subject to profiling. |
| Recommended | 6–8 modern CPU cores; 32 GB RAM; dedicated GPU with 8–12 GB VRAM; SSD/NVMe | 1080p high settings with 60 fps target; fuller crowd and simulation density. |
| High | 8+ modern CPU cores; 32–64 GB RAM; dedicated GPU with 16 GB+ VRAM; NVMe SSD | Higher settings, higher resolution and greater simulation density where measured. |

These tiers intentionally use broad classes rather than naming a specific CPU/GPU generation. Hardware performance varies substantially between products with similar core counts or memory capacities. A benchmark scene and tested device list must replace these indicative descriptions before release.

## 2. Android tiers

| Tier | Profile | Target approach |
|---|---|---|
| Minimum candidate | Recent mid-range SoC, 6 GB RAM, supported graphics API, adequate free storage | Lower resolution scale, reduced shadows, effects, crowd and simulation range; 30 fps target. |
| Recommended candidate | Upper-midrange SoC, 8 GB RAM | Balanced quality and stable frame pacing; 30–60 fps depending on sustained thermal performance. |
| High reference | POCO F7 class or better, 12 GB RAM class | High Android profile; evaluate sustained 60 fps rather than assuming it. |

Exact SoC/GPU support, OS versions, RAM requirements, thermal limits and store compatibility must be established through a physical-device matrix. The POCO F7 is the first high-capability reference, not the minimum requirement.

## 3. Performance budgets

Frame-time targets:
- 60 fps: 16.67 ms total frame budget.
- 30 fps: 33.33 ms total frame budget.

Averages alone are insufficient. Record median, 95th and 99th percentile frame times, worst spikes, CPU/GPU split and loading hitches. For a stable 60 fps target, the system should leave headroom rather than constantly consuming the entire 16.67 ms.

## 4. Memory and streaming policy

- Keep active-region memory bounded and measured.
- Avoid loading all NPC actors, interiors and world assets simultaneously.
- Track peak and steady-state RAM/VRAM separately.
- Test travel across region boundaries and repeated enter/exit cycles.
- Detect memory growth after long sessions.
- Provide low-memory fallback behaviour and graceful asset eviction.
- Keep save data separate from transient render/animation state.

Numerical memory budgets remain OPEN until the first packaged build is profiled on representative devices.

## 5. Quality scalability

Graphics and simulation density must be independently scalable. A player on a weaker device should be able to reduce visual effects without arbitrarily changing important world outcomes.

Configurable groups should include:
- render resolution and upscaling;
- shadow quality and distance;
- geometry/foliage distance;
- material and post-processing complexity;
- effects and particles;
- crowd density and animation update rate;
- NPC simulation distance and update cadence;
- audio voice count and environmental layers;
- streaming pool sizes.

## 6. Sustained Android testing

A short benchmark is not sufficient. Record:
- device model and exact SoC/RAM/storage variant;
- OS version and game build;
- resolution scale and graphics preset;
- frame-time percentiles and CPU/GPU timings;
- memory high-water marks;
- temperature and thermal throttling;
- battery/power behaviour;
- test duration and ambient conditions;
- loading, shader compilation and streaming stalls.

Test after thermal soak and repeat runs. Do not promise 60 fps from a single short session.

## 7. Windows validation

Test at minimum:
- low-end supported configuration;
- recommended configuration;
- high-end configuration;
- integrated GPU only if explicitly included in support scope;
- multiple resolutions and display refresh rates;
- cold start, long session, region traversal and save/load.

## 8. Release policy

A hardware tier becomes **SUPPORTED** only after:
1. a packaged build runs on the named device/configuration;
2. critical gameplay and save/load tests pass;
3. sustained performance is measured;
4. thermal and memory behaviour are acceptable;
5. known limitations are documented.

Until then, it remains a planning target, not a guarantee.
