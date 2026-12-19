# Needs and Daily Life Balancing / Bisogni e bilanciamento della vita quotidiana

**Status:** PROPOSED — tuning framework for the first needs prototype.

## Purpose
Needs create context and trade-offs, not an endless checklist of chores. The player should be able to live a varied life without spending most of the session repeatedly filling meters.

## Initial dimensions
- Hunger, thirst and hygiene.
- Energy/fatigue and stress.
- Social contact.
- Later candidates such as health, comfort, temperature and safety remain separate systems only when they produce distinct decisions.

## Scale and cadence
The reference prototype uses 0–100 pressure values: 0 means no current pressure, 100 means critical pressure. This is a technical convention, not a medical model. Values need UI descriptions and context-specific consequences before player-facing use.

Needs update on world-time steps, not rendered frames. Distant NPCs may use aggregated elapsed-time calculations. Critical interactions can apply immediate deltas. Clamps prevent values outside configured bounds.

The initial Python rates are scaffolding only. They are not final balancing values and must not be interpreted as scientifically validated physiology.

## Consequences and recovery
High need pressure can influence action quality, willingness to accept work or social commitments, comfort presentation, schedule reliability and recovery time. Avoid sudden irreversible failure from ordinary needs in the first prototype. Severe health outcomes require a separately designed and tested health system.

## Player control and NPC differences
Allow optional automation for repetitive routines where appropriate. Provide clear feedback before a need becomes critical. Rates may vary by activity, environment and individual context, but not through deterministic identity stereotypes.

## Acceptance tests
- Needs remain within bounds during long simulations.
- Elapsed-time updates are independent of frame rate.
- Rest and selected activities change intended needs.
- High pressure produces documented effects.
- Players can recover from ordinary poor planning.
- Distant simulation approximates the same result within declared tolerance.
