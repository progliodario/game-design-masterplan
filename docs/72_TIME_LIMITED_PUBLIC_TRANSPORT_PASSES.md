# Time-Limited Public Transport Passes / Abbonamenti temporanei ai mezzi pubblici

**Status:** IMPLEMENTED in the engine-independent reference prototype; **PROPOSED** as a final-game feature pending owner approval and wider fare-system design.  
**Dependency:** documents 66–71 and the route/transit model in `prototype/reference_sim`.

## 1. Purpose / Obiettivo

Add a small fare-product layer above scheduled public transport. A character can buy a pass that is valid for a defined number of simulated minutes and for selected transport modes. A covered boarding does not incur the ordinary per-boarding fare.

This is a technical extension of the reference simulation, not a commitment to the final game's complete ticketing policy.

## 2. Current data model / Modello dati attuale

`TransitPass` stores:
- unique `pass_id`;
- `owner_id`, binding the pass to one person;
- a unique list of covered modes;
- timezone-aware `valid_from` and `expires_at`;
- purchase price in integer cents;
- issuer/operator account, which must match the transport line's operating account for the pass to cover a boarding.

Supported modes in this prototype: bus, tram, metro, train and ferry.

The model rejects missing identifiers, duplicate or unsupported modes, non-positive prices and invalid or non-positive validity intervals.

## 3. Purchase lifecycle / Acquisto

`World.buy_transit_pass(person_id, pass_id, duration_minutes, modes, price_cents, seller_account)`:
1. validates the person, unique pass ID, positive duration, supported mode list and positive price;
2. validates the destination account;
3. sets the start to the current simulated world clock and expiry to start plus duration;
4. transfers the purchase price from the buyer to the seller account through the existing transaction ledger;
5. records the pass and emits a purchase event.

The purchase is atomic with respect to insufficient funds: the pass is not created and balances/transactions remain unchanged when payment fails. The pass is activated immediately; future-dated activation, refunds, renewals and transferable passes are outside the current model.

## 4. Fare evaluation / Calcolo della tariffa

The planner evaluates coverage at the scheduled departure time of each boarding, not simply at the time the journey was requested.

The validity interval is start-inclusive and expiry-exclusive:

`valid_from <= boarding_time < expires_at`

A pass only covers its owner, a mode explicitly listed on the pass and a line operated by the same account that issued the pass. A pass issued by one operator is not silently accepted by another operator. On a covered boarding, the leg fare is zero and the plan records the pass ID. If an itinerary uses multiple lines, coverage is evaluated separately for each new boarding. A pass can therefore cover a first leg and expire before a later transfer; the later leg then pays its normal fare.

Continuing on the same line in the same direction is treated as one boarding under the existing fare rule. No second fare is charged merely because the passenger passes another stop.

If more than one owned pass covers a boarding, the planner selects the one with the earliest expiry; ties are broken by pass ID for deterministic results. Passes are time-based and are not consumed by use.

## 5. Persistence and migration / Persistenza e migrazione

Passes are part of the world snapshot and survive JSON round-trip and local SaveStore persistence. An end-to-end file test now purchases a pass, writes the world through the SaveStore envelope/checksum path, reloads it and confirms the restored pass still waives the covered fare. The world schema advances from v27 to v28. Loading a v27 snapshot creates an empty `transit_passes` collection, preserving compatibility with the immediately preceding schema.

Snapshot validation checks that each map key matches the pass ID, the owner exists and the seller account is valid.

## 6. Automated verification / Verifiche automatiche

The added regression coverage includes:
- purchase debit, seller credit and validity timestamps;
- ordinary fare waiver for a covered mode;
- integrated coverage across a bus-to-tram transfer when both lines share the issuing operator;
- partial coverage when only one mode is included;
- validity checked at the actual departure instant;
- expiry between two transfer boardings;
- deterministic choice between overlapping passes;
- owner-only eligibility and rejection on a different operator's line;
- scheduled NPC commute use without a second fare charge or duplicate ledger transaction;
- exact activation-boundary inclusion and expiry-boundary exclusion at the scheduled boarding minute;
- snapshot round-trip, actual local SaveStore file round-trip and v27-to-v28 migration;
- rejection of unaffordable purchases and malformed products;
- rejection of a pass with an unknown owner.

## 7. Explicit non-goals / Cosa non è ancora incluso

This prototype does not yet model:
- geographic fare zones, distance bands or route-specific products;
- daily/weekly/monthly calendar passes or calendar-day expiry;
- fare caps, fare capping across modes or account-based best-fare calculation;
- transfer windows, tap-in/tap-out validation or platform barriers;
- cross-operator acceptance or settlement between multiple operators;
- concessions, age/student/senior eligibility, group/family tickets or staff privileges;
- stored-value cards, passes with remaining trips, refunds or automatic renewal;
- passenger capacity, inspection/fines for ticket evasion or real-time validation;
- a player-facing ticket shop, inventory UI or localisation.

These are separate design decisions. Their absence must not be interpreted as a final-game rejection.

## 8. Acceptance boundary / Confine della verifica

The current feature is complete only as reference-kernel logic with automated tests. It does not yet demonstrate UI, real-time timetable data, production transit operations, engine integration or platform performance. Any move into the playable vertical slice requires owner-approved scope, UI and accessibility design, and integration tests.
