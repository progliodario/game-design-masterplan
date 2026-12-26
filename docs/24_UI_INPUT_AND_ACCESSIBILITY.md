# UI, Input and Accessibility / Interfaccia, controlli e accessibilità

**Status:** PROPOSED — cross-platform interaction framework.

## 1. One action model, multiple input devices

Gameplay actions must be independent from device-specific input. Keyboard/mouse, controller and touch map to the same semantic actions: move, look, interact, confirm, cancel, inventory, map, phone and context menus.

Do not duplicate gameplay logic for each platform.

## 2. Windows interface

Baseline:
- keyboard and mouse;
- remappable bindings;
- mouse sensitivity and inversion;
- optional controller support;
- scalable UI and safe text sizes;
- clear focus navigation for menus;
- pause and window mode behaviour.

## 3. Android interface

Baseline:
- touch-first movement and camera;
- adjustable control positions and sizes;
- safe-area handling and aspect-ratio adaptation;
- touch target spacing;
- contextual action button(s);
- optional controller support;
- pause/resume and app lifecycle recovery.

Avoid placing critical controls beneath system gestures or device cut-outs. Keep screen clutter low; reveal context-sensitive actions when relevant.

## 4. Interaction design

Prioritize:
- contextual prompts;
- small action sets;
- clear unavailable-state feedback;
- cancel and undo where safe;
- consistent navigation patterns;
- explicit confirmation for destructive or expensive actions;
- previews for appearance, purchases and property commitments.

Do not expose hidden simulation variables through the player UI unless they are meant to be known. Developer diagnostics remain separate.

## 5. Accessibility options

Candidate settings:
- subtitles, size, background and speaker labels;
- text size and UI scale;
- colour/contrast alternatives;
- reduced camera shake and motion;
- sensitivity and aim/look assistance;
- hold/toggle options;
- input remapping;
- audio mix and dynamic range;
- simplified selected repetitive tasks;
- adjustable notification density.

Accessibility settings should not erase important world consequences; they change presentation or interaction burden.

## 6. Information architecture

Core interfaces:
- character and needs;
- inventory and equipment;
- phone/communications;
- map and navigation;
- relationships and contacts;
- work and education;
- finances and transactions;
- property and household;
- settings and accessibility;
- save/load.

Only show interfaces when relevant. Avoid a single overwhelming dashboard containing every simulation system.

## 7. Feedback and discoverability

Players should understand:
- what action is available;
- what it will cost in time/resources where knowable;
- why an action failed when the character can know;
- what changed after an important event;
- whether a save completed;
- whether a control is currently unavailable.

Use sound, animation, text and icon feedback together; do not rely on colour alone.

## 8. Acceptance tests

- all critical actions can be completed using keyboard/mouse and touch;
- controls can be remapped without losing access to essential actions;
- touch UI adapts to supported aspect ratios and safe areas;
- menus are navigable and readable;
- accessibility settings persist across sessions;
- app pause/resume does not corrupt simulation or save state;
- destructive actions have suitable confirmation and recovery.
