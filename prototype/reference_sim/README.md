# Reference Simulation Kernel

Engine-independent Python reference prototype for validating core simulation rules. It is not the playable game, has no graphics and does not select the final engine.

## Included systems
- Stable person, building, product, business and job identifiers, with age/life-stage progression, flexible directed family links, purchased goods carried in personal inventory, weight-based carry limits, person-to-person transfers and consumable effects on daily needs.
- World clock, daily schedule recurrence, hourly need updates, need-driven NPC activities (eat, drink, shower, sleep, rest and household socializing) and arrival-time-aware NPC commutes.
- Hunger, thirst, hygiene, fatigue, stress and social-contact pressure.
- Home assignment with capacity and occupancy consistency, flexible households, shared finances, residential leases, deposits, monthly rent, arrears, landlord accounts, metered utility bills and appliance-driven electricity consumption.
- Business accounts, product catalogues, stock purchases, customer sales, opening hours, automatic reorder policies, paid supplier orders, scheduled deliveries, daily operating costs, insolvency recovery and business-funded payroll.
- Business service catalogues, prepaid bookings, FIFO queue dispatch, business/worker capacity limits, qualified worker assignment, material consumption, timed delivery, cancellation refunds and persistent service orders.
- Skill-gated hiring and structured work-task lifecycle (offer, acceptance, preparation, active work, pause/resume, submission, approval, failure/cancellation, exactly-once payment and skill growth).
- Directed relationship dimensions, context-aware social interactions (greeting, conversation, compliments, help, arguments, apologies, favors and invitations) and causal event history.
- Contextual object interactions, persistent storage containers with public/private/restricted access, ownership and granted permissions, adult-only revocable consent requests for non-explicit affection, and abstract trespass detection with witness/security response and fines.
- JSON snapshot round-trip with schema and reference validation.
- Atomic file-based manual save slots, SHA-256 integrity checks, previous-generation backup recovery and rotating autosaves.
- Route graph with mode-aware shortest-time pathfinding, player travel, persistent NPC journeys, temporary/permanent road closures with timed reopening, owned/shared motor vehicles, driver permissions, fuel consumption, refueling, odometers, condition wear and paid repairs.
- Regional weather states (temperature, rain/snow, wind and visibility) that alter travel times by transport mode.
- Scheduled regional weather transitions applied on the simulation clock and persisted across saves.
- Deterministic sample district scenario.

## Test status

**275 tests passed** in GitHub Actions on Python 3.11, including work-task lifecycle, exactly-once payment, schema migration, NPC commutes, weather-aware routing, scheduled weather transitions, the demo district's daily weather change and business/economy transactions, opening-hour constraints, service orders and insolvency recovery. [View CI run](https://github.com/progliodario/game-design-masterplan/actions/runs/50558294808).

## Run tests
```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```
Python 3.10+ recommended. No third-party dependencies.

## Run sample scenario
```bash
PYTHONPATH=src python run_demo.py
```

## Current limitations
- SaveStore uses atomic file replacement, checksum validation, one previous-generation backup and rotating local autosaves. It is not yet integrated with an engine UI, cloud sync, encryption or multi-process locking. Schema v2-v6 snapshots are migrated to v7; schema v7 to v8; schema v8 to v9; schema v9 to v10; schema v10 to v11; schema v11 to v12; schema v12 to v13; schema v13 to v14; schema v14 to v15.
- NPC commute planning uses authored route minutes and fixed modes; there is no traffic, congestion, timetable service, dynamic closure, rerouting or full navigation. Cross-midnight arrival windows are not yet modeled. Weather forecasts can now schedule deterministic regional state changes on the simulation clock. A physical climate/front generator and seasonal forecast model remain future work.
- Need rates are scaffolding values, not final balance or scientific physiology.
- Jobs not linked to a business still use synthetic employer accounts with a large test balance. Business-linked payroll uses actual business cash.
- Automatic eviction/legal procedures, property purchase/mortgages, lease negotiation, shared co-tenancy, appliance-driven utility consumption, physical utility networks, deposits held in escrow, taxes and landlord maintenance obligations are not implemented yet.
- Vehicle support currently covers fuel-powered cars, motorcycles, vans and trucks; electric drivetrains, vehicle damage simulation, traffic congestion and passenger seating are future work. Road closures are authored events, not a fully autonomous traffic/incident simulation. Trespass detection is a deterministic prototype rule, not a full police/court system. Autonomous activity selection is a first priority planner, not a full long-horizon NPC AI. No UI, rendering, networking, engine integration or packaged game.

This prototype validates data rules and exposes design gaps. It must not be mistaken for a playable vertical slice.
