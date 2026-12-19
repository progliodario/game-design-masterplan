# Daily Schedules and Autonomy / Routine quotidiane e autonomia

**Status:** PROPOSED — schedule and commitment system.

## Schedule model
A schedule is a set of time windows and commitments, not a sequence of teleports. Entries should eventually support local start/end time, activity type, location and route requirements, priority, flexibility, recurrence, preparation/travel buffers, dependencies and cancellation rules.

The current reference prototype uses simple HH:MM entries to validate daily recurrence and event logging only.

## Daily anchors
Common anchors can include sleep, work, school, meals, care, appointments and leisure. Not every character has every anchor. Schedules are generated from each person's occupation, household, preferences, resources and commitments.

## Feasibility checks
Before executing an activity, an NPC should evaluate destination validity, reachability, opening hours, access, travel time, transport availability, current needs, resources and conflicting commitments.

## Interruptions and replanning
Delays, weather, illness, social requests or closures may force an NPC to continue, postpone, cancel, substitute or ask for help. Record the reason; do not silently erase commitments.

## Autonomy without omniscience
NPCs plan using local knowledge, remembered information and reasonable inferences. They should not know hidden player actions, unseen events or private conversations unless information reaches them through a plausible channel.

## Simulation LOD
Nearby agents run detailed plans and movement. Distant agents resolve commitments using abstract travel and activity outcomes. Both levels share schedule definitions and state transitions.

## Acceptance tests
- Schedules recur on correct local dates.
- Repeated updates do not duplicate commitments.
- Travel time and opening hours constrain activities.
- Interruptions create traceable replanning decisions.
- Schedules survive save/load and time-zone policy is explicit.
- Low-detail simulation does not create impossible instant travel.


## Need-driven autonomous activities (reference prototype)

The prototype now has a deterministic priority planner for idle NPCs. It can start eating or drinking when the person owns a suitable consumable, showering or sleeping/resting at home, and socializing with a co-located member of the same household. Activities take simulated time and apply their need effects only on completion. Active work and travel prevent personal activity starts. This is a first priority-based planner, not a long-horizon goal planner or full behavioral AI.
