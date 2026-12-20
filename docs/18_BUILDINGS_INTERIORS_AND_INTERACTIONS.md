# Buildings, Interiors and Interactions / Edifici, interni e interazioni

**Status:** PROPOSED — world-interaction design baseline.

## 1. Building model

A building is a persistent simulation entity, not just a mesh. It can contain:
- stable ID and building type;
- address/region and spatial footprint;
- ownership, tenancy and occupancy;
- access policy and opening hours;
- floors, rooms and navigation links;
- utilities and service status;
- condition, damage and maintenance state;
- businesses, households or public services;
- persistent object references;
- audio and environmental properties.

Visual actors may stream in and out. Building state remains authoritative in the simulation data.

## 2. Building categories

The content catalogue should cover:
- detached and multi-unit housing;
- apartment blocks and shared residences;
- retail and food-service premises;
- offices and coworking spaces;
- factories, workshops and warehouses;
- schools, libraries and educational facilities;
- clinics, hospitals and care facilities;
- government and public-service buildings;
- leisure, sport and cultural venues;
- transport hubs and parking;
- farms, utilities and infrastructure;
- construction and redevelopment sites.

Important locations receive authored layouts. Reusable building kits and procedural room plans can expand lower-priority content under validation.

## 3. Interior hierarchy

Use a room graph:
- building;
- floor/level;
- room;
- doorway/portal;
- interactable object;
- access and occupancy metadata.

Each room can define navigation, lighting, acoustic profile, temperature, furniture anchors, interaction points and allowed activities. The system should not require every room to be a unique bespoke level.

## 4. Access evaluation

Access is a contextual decision, not a binary property on a door. Evaluate:
- public/private/restricted classification;
- opening hours and temporary closures;
- owner/tenant/employee permissions;
- invitations, appointments and service eligibility;
- keys, credentials and access devices;
- current occupancy and safety restrictions;
- alarms, witnesses and evidence state;
- local rules and current world events.

The game may allow the player to attempt an action that is not permitted. The outcome and consequences must emerge from the fictional simulation. This document intentionally does not specify real-world bypass methods.

## 5. Object interaction model

An interactable definition should include:
- stable object type and instance ID;
- interaction verbs supported;
- preconditions;
- target state transitions;
- time and resource costs;
- animation and audio events;
- skill or tool modifiers where relevant;
- interruption rules;
- persistence policy;
- accessibility labels and input hints.

Use contextual interaction sets. A chair can support sit/stand; a workstation can support use/work; a door can support open/close/knock/request entry depending on access context. Do not expose dozens of meaningless options on every object.

## 6. Interaction selection and UX

- Prefer proximity/context prompts over a giant universal command list.
- Support keyboard/mouse, controller and touch through one action abstraction.
- Keep critical interactions reachable with touch targets.
- Show why an action is unavailable when the reason is knowable to the character.
- Separate player knowledge from hidden simulation state.
- Support cancel, interruption and recovery.
- Avoid accidental interactions during movement.

## 7. Persistence and object state

Persistent object changes include ownership, placement, damage, repair, use state, storage contents and access changes. Store compact state deltas against authored templates rather than serializing every static mesh and default property.

On region reload, reconstruct the building and apply its saved state overlays. Test repeated streaming cycles for duplication, missing objects and stale references.

## 8. Interiors and performance

- Stream interiors by proximity and relevance.
- Use room/portal visibility and occlusion where appropriate.
- Use shared material and mesh sets with LODs.
- Avoid loading all interior NPCs and objects when the building is inactive.
- Preserve critical simulation state when visual rooms unload.
- Profile transitions between outdoors and interiors on both platforms.

## 9. Vertical slice building set

Prototype set:
- one residential building with multiple access contexts;
- one small retail/service premises;
- one workplace;
- one public indoor location;
- one restricted or appointment-based service interior;
- outdoor public space and a transit/vehicle point.

Each must test a different access, occupancy or interaction rule.

## 10. Acceptance tests

- Building and room IDs remain stable across streaming and save/load.
- Access rules produce explainable outcomes.
- The same interaction is reachable from each supported input layer.
- Persistent object state survives region unload/reload.
- Room acoustics and ambience change appropriately at thresholds.
- Interiors do not cause uncontrolled memory growth.
- NPC schedules can route to workplaces and homes without invalid destinations.
