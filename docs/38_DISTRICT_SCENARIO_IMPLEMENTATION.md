# District Scenario Implementation / Implementazione dello scenario di quartiere

**Status:** IMPLEMENTED IN REFERENCE PROTOTYPE — data-only systems scenario.

## 1. Scenario purpose
The reference district connects the prototype's independent systems in one reproducible setup. It is not a 3D level and its fictional names and route data are test fixtures.

## 2. Population and places
The scenario creates three residents, two residential buildings, one retail premises and one workshop. Two jobs are defined and assigned using skill requirements. Household occupancy and employment references are validated.

## 3. Social state
Two residents have separate trust values toward each other. The values intentionally differ to demonstrate that relationships are directed and asymmetric.

## 4. Movement
Four route nodes represent two residential areas, a market and a workshop. Authored walking/bicycle edges connect them. A resident can travel through the graph, advancing the world clock and generating a journey event.

## 5. Work and economy
A resident can complete a shift and receive wages through the prototype transaction ledger. Work experience increases. Employer accounts are synthetic test participants and not a final business-finance implementation.

## 6. Test coverage
The scenario integration tests check population coherence, route travel, schedule events, work income, asymmetric relationships and snapshot round-trip.

## 7. Limitations
No rendered buildings, collision, navmesh, traffic, customers, supplier chain, full workplace task state machine or rich NPC planning exists yet. The scenario proves only the connected data-level rules.
