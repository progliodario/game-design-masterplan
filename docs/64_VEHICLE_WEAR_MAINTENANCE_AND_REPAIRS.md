# Vehicle Wear, Maintenance and Repairs / Usura, manutenzione e riparazioni

## Scope
Vehicles now track total distance travelled and accumulated fractional wear. The prototype applies one condition point of wear per 100 km, carrying fractional distance between journeys so short trips accumulate correctly.

## Maintenance
- Odometer increases by the route distance after each completed drive.
- Wear remainder accumulates across journeys.
- Each completed 100 km reduces condition by one point.
- Condition is bounded from 0 to 100.
- A vehicle at condition 0 cannot be driven.
- Authorized owners/drivers can buy condition restoration from a provider account.
- Repair cost is condition points restored multiplied by the configured cents-per-point price.
- The repair payment is recorded in the shared transaction ledger.

## Persistence
Odometer, condition and fractional wear remainder are stored in the Vehicle record. Schema v24 migrates schema v23 snapshots.

## Limits
Wear is a simple distance threshold. There is no separate engine, tire, brake, battery or body-part condition, no age/calendar-based maintenance, no failure probability, no service parts inventory, no diagnostic process, no insurance claim and no vehicle inspection/registration simulation. Repair pricing is authored by the caller.

## Acceptance criteria
- Distance accumulates on every completed vehicle trip.
- Fractional wear carries over between trips.
- Condition decreases at the configured distance threshold.
- Authorized users can pay for condition restoration.
- Repairs cannot exceed maximum condition.
- Unauthorized repairs and insufficient funds are rejected.
- Vehicle maintenance state survives save/load.
