# Vertical Slice Specification / Specifica della vertical slice

**Status:** APPROVED INTERMEDIATE MILESTONE — scope baseline for the first integrated playable proof; not the final game or a reduction of the 1.0 vision.  
**Purpose:** prove that the game's core promise works as one coherent simulation before expanding the world.

## 1. Product question / Domanda da dimostrare

Can a player enter a compact modern district, live through a meaningful portion of an ordinary day, interact with persistent people and places, make consequential choices, save, leave, reload, and find the world in a coherent updated state?

La vertical slice non deve simulare tutto il mondo. Deve dimostrare che movimento, luoghi, persone, lavoro, relazioni, tempo, ambiente e persistenza funzionano insieme senza sembrare sistemi separati. Le esclusioni della slice sono temporanee e non significano che le feature siano state rimosse dalla visione finale. Il rilascio 1.0 avrà una propria matrice di scope e acceptance, più ampia della slice.

## 2. Slice boundaries / Confini

### Included
- One compact, dense, original district with a readable street layout.
- A small set of public spaces, residences, shops/services and workplaces.
- A mix of enterable interiors and exterior spaces.
- One fully customizable player character at a practical prototype level.
- A small cast of named persistent NPCs plus background population.
- A working day/night clock and a limited but reactive weather set.
- Walking and at least one additional transport mode, subject to prototype feasibility.
- Basic interaction, inventory/property references and access rules.
- A small set of jobs/tasks, wages, purchases and recurring expenses.
- Relationship dimensions such as familiarity, trust, affinity and remembered events.
- NPC schedules and simple autonomous goals.
- Autosave, multiple manual slots and reload validation.
- Windows and Android builds with separate quality profiles.

### Explicitly excluded from the first slice
- A whole country or planet.
- Hundreds of deeply simulated jobs.
- Full life-cycle simulation across generations.
- Complete legal, political, financial or healthcare institutions.
- Online multiplayer, persistent servers or cloud accounts.
- Every vehicle class, every interior type or every possible animation.
- A promise of 1080p/60 fps on unprofiled hardware.

## 3. District composition / Composizione del quartiere

The district should be small enough to profile but varied enough to test systems:
- a residential block with different access permissions;
- a commercial street with at least two service types;
- a workplace with a basic task loop;
- a public meeting place;
- a transit connection or vehicle access point;
- a small outdoor space affected by weather and time;
- several interiors with different room acoustics and interaction affordances.

The layout is an original fictional place. Real-world city geography may inform plausibility, but no real private address or identifiable resident data is to be copied.

## 4. Player experience loop / Ciclo di gioco

1. Choose or create a character.
2. Enter the district and inspect available places, people and opportunities.
3. Choose an activity: work, socialize, shop, explore, rest or pursue another available action.
4. The world evaluates time, access, resources, skills, relationships and local context.
5. NPCs continue their own routines and may react to the player's actions.
6. Money, inventory, relationships, schedules and local state update.
7. Save, exit, reload and verify continuity.

No mandatory quest chain is required. The prototype should expose opportunities through the world and its systems rather than a single prescribed storyline.

**Current production increment / Incremento di produzione corrente:** the home prototype now exposes meal, sleep, shower and relaxation activities that change player-owned hunger, energy, hygiene, fun and social needs; meals deduct €5 from a starter wallet. A district job board starts a 30-minute shift and awards €40 on completion. Needs decay with world time, including an offline fallback. This is a local host-side gameplay prototype only: player identity, wallet ledger and needs still require an authoritative SimulationBridge command/read-model contract before the vertical-slice integration gate.

## 5. Minimum content quantities / Quantità minime indicative

These are prototype targets, not final-world promises:
- 1 district;
- 8–12 accessible building shells, with 4–6 interiors given meaningful interaction;
- 12–20 named NPCs with persistent identity;
- 30–60 background agents represented with cheaper simulation where needed;
- 3–5 job/task templates;
- 5–8 interaction families;
- 2 transport approaches if the second can be implemented without destabilizing the build;
- 3 weather states and a day/night cycle;
- 2 manual save slots plus autosave.

Quantities may be reduced if quality, stability or platform profiling shows the slice is overloaded. A smaller reliable slice is preferable to a larger non-functional one.

## 6. Required system demonstrations / Dimostrazioni richieste

| System | Required proof |
|---|---|
| Movement and camera | Stable traversal, collision, interaction range and camera behaviour. |
| World streaming | District cells load without obvious visible stalls. |
| Interiors and access | Public, private and restricted access states are distinct and persistent. |
| NPC identity | Named NPC state survives leaving the area and reloading. |
| NPC autonomy | NPCs follow schedules and react to at least a few meaningful disruptions. |
| Time and weather | Time advances independently of frame rate; weather affects presentation and selected activities. |
| Work and economy | A task can produce income; a purchase or expense changes the balance. |
| Relationships | Interaction history changes at least two relationship dimensions and can be saved. |
| Consequences | A consequential action changes a persistent world or social state. |
| Save/load | Manual and automatic saves recover a consistent state. |
| Platform input | Keyboard/mouse and touch can invoke the same gameplay actions. |

## 7. Acceptance gates / Criteri di accettazione

The slice is accepted only when:
- a complete short play session can be performed on Windows and Android;
- the same core gameplay actions work through each platform's input layer;
- a saved session reloads without losing or duplicating key entities;
- NPCs do not reset to arbitrary default states after streaming;
- no critical progression blocker or repeatable save corruption is known;
- performance, memory and thermal behaviour are measured and reported on named devices;
- major frame-time spikes and loading stalls are logged, not hidden by average FPS;
- the prototype's limitations and deferred features are documented.

## 8. Test scenarios / Scenari di test

**Scenario A — Ordinary day:** start at home, travel to a workplace, complete a task, receive income, buy an item, return home and save.

**Scenario B — Social continuity:** meet a named NPC, create a memorable interaction, leave the district, advance time, return and verify changed schedule/relationship state.

**Scenario C — Access and consequence:** attempt to enter a restricted space; verify that access rules, witnesses, ownership and any resulting response are coherent. This is a fictional systems test, not real-world instruction.

**Scenario D — Weather and time:** perform the same outdoor activity in different weather/time conditions and verify context-sensitive feedback.

**Scenario E — Save recovery:** save in a stable state, interrupt a subsequent session, reload the last known-good state and verify integrity.

## 9. Milestone outputs / Deliverable

- packaged Windows build;
- packaged Android build;
- repeatable benchmark scene and test scripts;
- district content inventory;
- system demonstration checklist;
- known-issues register;
- performance report;
- save/load test report;
- recommendation to approve, revise or reduce the next milestone.

## 10. Decision rule

Do not expand the district merely because it looks good. Expand only after the core loop, persistence and target-device performance are demonstrated. If a feature threatens stability, isolate it behind a module boundary and defer it rather than weakening the whole slice.
