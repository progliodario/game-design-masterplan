# LIFE SIMULATION WORLD — Godot production project

**Status / Stato:** first production-game bootstrap and compact playable-prototype implementation. Godot 4.8 headless gameplay smoke passed on source commit `0b49f5365cc780d6efe5f82fbc0822161cf406e0`. The Windows export preset and automated Windows build/runtime smoke are now included; their result remains pending until this workflow completes on the current commit. This is not yet the release vertical slice.

## Toolchain

- Godot **4.8-stable**, standard build, GDScript (no .NET).
- Engine pin: engine-version.txt.
- No third-party plugins, paid services or external assets.
- Renderer: Godot Mobile renderer, chosen as a common initial Windows/Android baseline. Visual quality and target-device performance remain unmeasured.

Download the exact standard build from the official Godot 4.8 archive:
https://godotengine.org/download/archive/4.8-stable/

Open project.godot in the editor and press F6/F5 to run the current scene/project.

## Current gameplay bootstrap

The scene builds a small original district from primitive meshes at runtime: street, plaza, park, enterable home interior, simple furniture and ambient lighting. It includes:

- a CharacterBody3D player with third-person spring-arm camera, collision, walking, sprint and jump;
- keyboard and mouse controls on desktop, basic on-screen movement/action buttons and right-side drag camera look on Android/iOS;
- a hinged, usable front door;
- one NPC with a bounded waypoint routine and short interaction dialogue;
- interaction prompt, HUD message feedback and pause/save/load menu;
- a versioned prototype save file at user://life_sim_save_v1.json, preserving player transform, door state and NPC waypoint index.

The NPC routine is deliberately a small presentation-side placeholder, not the full authoritative simulation. The save file is also a first local prototype and does not yet use the Python SaveStore/SimulationBridge, migration, backup or platform durability guarantees.

## Controls

| Action | Desktop | Touch |
|---|---|---|
| Move | W/A/S/D or arrow keys | Direction pad |
| Look | Mouse | Drag on right side of the screen |
| Sprint | Shift | — |
| Jump | Space | SALTA |
| Interact | E | USA |
| Pause | Esc | Ⅱ |
| Save / load | F5 / F9 or pause menu | Pause menu |

Approach the door or NPC and use E/USA when the interaction prompt appears. Move the player through the doorway to explore the simple interior.

## Windows development build

The project includes a committed `export_presets.cfg` with an unsigned Windows Desktop x86_64 debug preset. The GitHub Actions workflow downloads the official Godot 4.8 editor and export templates, installs only the Windows x86_64 templates, runs the gameplay acceptance smoke on Windows, exports `LIFE_SIMULATION_WORLD.exe`, starts it in headless mode, records its SHA-256 and uploads a 14-day ZIP artifact. This validates export and process startup; it does not replace manual Windows UI testing or a signed public release.

## Headless checks

With the Godot 4.8 standard executable and the project root as the working directory, run:

    godot --headless --editor --path production/godot --quit-after 5
    godot --headless --path production/godot --script res://tests/headless_smoke.gd

The smoke checks scene construction, required gameplay actors, door interaction and a save/load round-trip. It does not replace manual Windows/Android interaction, packaging, sustained-performance or persistence qualification.

## Next production increments

1. Verify the Windows development export workflow and its executable artifact on the exact commit.
2. Run the exported scene manually on Windows, tune movement/camera/door collision and refine touch/desktop input.
3. Replace the NPC placeholder routine and local save with a Godot production adapter over the authoritative simulation contract in docs/74_ENGINE_SIMULATION_BRIDGE_CONTRACT.md.
4. Add proper character animation, sound, interior traversal, contextual object framework and Android export preset/device smoke.
