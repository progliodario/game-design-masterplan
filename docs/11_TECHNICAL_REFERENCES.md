# Technical References / Riferimenti tecnici

Official sources reviewed on 19 December 2026. Re-check versions, requirements and license terms before implementation or release.

## Unreal Engine 5.9

1. [Unreal Engine 5.9 is now available](https://www.unrealengine.com/news/unreal-engine-5-9-is-now-available?lang=en) — release overview and new features.
2. [World Partition](https://dev.epicgames.com/documentation/unreal-engine/world-partition-in-unreal-engine?lang=en) — streamable world cells and region loading.
3. [Mass Entity overview](https://dev.epicgames.com/documentation/unreal-engine/overview-of-mass-entity-in-unreal-engine) — data-oriented entity framework.
4. [Mass Gameplay overview](https://dev.epicgames.com/documentation/unreal-engine/overview-of-mass-gameplay-in-unreal-engine) — representation, spawning, LOD, replication and StateTree systems.
5. [Android device profiles and scalability](https://dev.epicgames.com/documentation/unreal-engine/customizing-device-profiles-and-scalability-in-unreal-engine-projects-for-android) — platform-specific quality configuration.
6. [Performance profiling and configuration](https://dev.epicgames.com/documentation/unreal-engine/introduction-to-performance-profiling-and-configuration-in-unreal-engine) — Unreal Insights, frame time and device profiles.
7. [Android profiling with platform-native tools](https://dev.epicgames.com/documentation/unreal-engine/profile-android-projects-with-platformnative-tools) — CPU, GPU, memory, scheduling, thermal and power measurements.
8. [Mobile rendering feature reference](https://dev.epicgames.com/documentation/unreal-engine/rendering-features-reference) — Android rendering feature support.
9. [Lumen on mobile](https://dev.epicgames.com/documentation/unreal-engine/using-lumen-global-illumination-on-mobile-in-unreal-engine) — experimental mobile support and limitations.
10. [Android development requirements](https://dev.epicgames.com/documentation/unreal-engine/android-development-requirements-for-unreal-engine) — current SDK and device requirements.

## Licensing

11. [Unreal Engine licensing](https://www.unrealengine.com/license) — current terms and royalty framework.
12. [Unreal Engine 5.9 EULA changes, 10 December 2026](https://www.unrealengine.com/news/whats-changing-in-the-unreal-engine-eula-with-5-9?lang=en-US) — current license changes and royalty terms.

## Alternative benchmark candidate

13. [Godot license](https://godotengine.org/license/) — MIT license and redistribution obligations.
14. [Godot renderer overview](https://docs.godotengine.org/en/latest/tutorials/rendering/renderers.html) — Forward+, Mobile and Compatibility renderers.
15. [Godot system requirements](https://docs.godotengine.org/en/stable/about/system_requirements.html) — documented hardware and OS requirements.

## Decision note

Unreal Engine 5.9 is the leading candidate because high-fidelity 3D and large-world tooling are major priorities. Godot remains a possible fallback or benchmark for cost and platform flexibility. The final choice must be based on a working prototype on actual target hardware, not on feature lists alone.
