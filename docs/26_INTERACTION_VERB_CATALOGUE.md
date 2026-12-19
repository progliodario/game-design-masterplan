# Interaction Verb Catalogue / Catalogo delle interazioni

**Status:** PROPOSED — reusable action vocabulary for player, NPCs and objects.

## 1. Purpose

The interaction catalogue defines a shared vocabulary so that characters, objects and systems can interact consistently. It is not a fixed menu that limits player creativity. Context determines which verbs are available, what they mean and what outcomes are possible.

## 2. Core interaction families

### Movement and spatial
Move, turn, look, approach, follow, lead, wait, sit, stand, lie down, climb where supported, enter, exit, board, disembark.

### Object handling
Inspect, pick up, put down, carry, store, retrieve, equip, unequip, open, close, use, activate, deactivate, move, place, repair, clean, maintain, discard, transfer ownership.

### Communication
Greet, introduce, talk, ask, answer, listen, call, message, invite, request, negotiate, complain, apologize, thank, refuse, end conversation.

### Social and relationship
Spend time, help, cooperate, teach, learn, comfort, celebrate, disagree, argue, reconcile, set boundary, request consent, decline, end relationship.

### Work and learning
Apply, interview, accept offer, reject offer, clock in, perform task, report result, train, study, attend class, practice, submit work, receive feedback.

### Commerce and services
Browse, compare, request service, order, buy, sell, rent, lease, pay, refund, book, cancel, collect, return, repair service.

### Property and access
Request entry, show invitation, unlock with authorized access, lock, reserve, claim ownership, report damage, inspect condition, grant permission, revoke permission.

### Vehicle and transport
Enter, exit, start, stop, drive, ride, park, refuel/recharge, load, unload, purchase ticket, board service, change route.

### Needs and leisure
Eat, drink, cook, rest, sleep, wash, groom, exercise, play, watch, read, create, perform, attend event, travel.

## 3. Interaction definition schema

Every verb/action definition should include:
- stable ID and localized name;
- valid actor and target categories;
- preconditions;
- target state transition;
- time/resource cost;
- animation and audio event references;
- skill/trait modifiers where applicable;
- interruption and cancellation policy;
- result event type;
- persistence requirements;
- player feedback and NPC knowledge rules.

## 4. Context resolution

The same verb can have different outcomes depending on:
- actor capabilities and current state;
- target type and condition;
- distance and line of sight;
- access rights;
- social relationship and boundaries;
- local rules and opening hours;
- time, weather and available resources.

A failed attempt should return a structured reason category. Show the player only information their character could reasonably know.

## 5. Player and NPC parity

Where sensible, player and NPCs use the same underlying action definitions. NPCs may have different planning and UI layers, but should not gain arbitrary world powers unavailable to the player. Abstracted distant NPC actions must preserve the same preconditions and consequences.

## 6. Extensibility

New interaction verbs should be data-authored when possible. Engine-specific code is reserved for genuinely new physical capabilities or system-level operations. Validate definitions at load time and reject invalid references.

## 7. Acceptance tests

- interaction definitions validate against schema;
- actions check preconditions before state mutation;
- cancel/interruption leaves state consistent;
- player and NPC action outcomes share core rules;
- localization and accessibility labels exist;
- action events can be traced in the simulation log.
