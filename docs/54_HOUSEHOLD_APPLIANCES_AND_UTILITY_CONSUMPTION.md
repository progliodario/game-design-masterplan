# Household Appliances and Utility Consumption / Elettrodomestici e consumo delle utenze

## Scope
A household appliance is a persistent object located in a building and owned by a person. Utility accounts can be billed to a person, business or shared household account, allowing roommates or family members to pool funds for common expenses. It has an on/off state and a data-driven consumption rate for one or more utility types, expressed in milliunits per simulated hour.

## Simulation
- Every simulated minute, each running appliance contributes one sixtieth of its hourly rate to the matching building utility meter.
- Fractional milliunit remainders are retained on the appliance so that long-term consumption is deterministic and does not lose rounding fractions.
- Switched-off appliances consume nothing.
- If a utility account is disconnected, appliances cannot be switched on and already-running appliances stop adding usage for that disconnected utility.
- Reconnection allows consumption to resume without resetting the appliance's state or accumulated remainder.

The demo district includes a refrigerator in Marta's home. Its electricity use contributes to the same meter that produces the monthly utility bill.

## Persistence
Appliance state, ownership, location, hourly consumption rates and fractional remainders are saved in schema v16. Schema v15 snapshots migrate to v16.

## Limits
Appliances are authored data objects. There is no appliance manufacturing catalogue, purchase/installation interaction, condition, repair, failure, standby power, temperature control, automatic thermostat, water consumption fixture, heating system, household automation or visual animation. Rates are deterministic tuning values rather than measured appliance specifications.

## Acceptance criteria
- A running appliance adds the configured hourly consumption over simulated minutes.
- Fractional remainders preserve exact long-run totals.
- Switched-off appliances consume no utility.
- Disconnected meters stop appliance consumption and prevent activation.
- Appliance state and remainders survive save/load.
- The demo refrigerator changes the household's metered electricity use.
