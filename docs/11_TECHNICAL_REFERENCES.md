# Technical References / Riferimenti tecnici

Official engine and platform sources checked during the provisional bootstrap decision on 24 December 2026. Re-check versions, requirements and licence terms before final qualification or release.

## Unreal Engine 5.9 — alternative comparison candidate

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

## Godot 4.8 — selected provisional production baseline

13. [Godot license](https://godotengine.org/license/) — MIT licence and redistribution obligations.
14. [Godot 4.8 Android export](https://docs.godotengine.org/en/4.8/tutorials/export/exporting_for_android.html) — official Android export workflow.
15. [Godot 4.8 Android plugins](https://docs.godotengine.org/en/4.8/tutorials/platform/android/android_plugin.html) — Android plugin v2 and Gradle/AAR integration.
16. [Godot renderer overview](https://docs.godotengine.org/en/4.8/tutorials/rendering/renderers.html) — Forward+, Mobile and Compatibility renderers.
17. [Godot system requirements](https://docs.godotengine.org/en/4.8/about/system_requirements.html) — documented hardware and OS requirements.
18. [Godot 4.8 Windows export](https://docs.godotengine.org/en/4.8/tutorials/export/exporting_for_windows.html) — reproducible Windows build pipeline.

## Decision note

Godot 4.8-stable Standard/GDScript is the **provisional** production bootstrap engine under DEC-047 and the standing delegation in DEC-038. The selection is based on official Windows/Android support, the MIT licence, and a lower-complexity zero-royalty path compatible with the €0 spending target. It is not a comparative performance or visual-quality verdict. Unreal Engine 5.9 remains a credible alternative for high-end world streaming, crowd simulation and content authoring; compare it only through the same reproducible packaged workload. Physical Windows/Android performance and target-device qualification remain OPEN and may revise the provisional decision.
