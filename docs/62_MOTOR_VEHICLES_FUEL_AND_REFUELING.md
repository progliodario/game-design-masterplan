# Motor Vehicles, Fuel and Refueling / Veicoli a motore, carburante e rifornimento

## Scope
The reference simulation supports fuel-powered cars, motorcycles, vans and trucks. A Vehicle has an owner account, current route location, fuel capacity and quantity, fuel consumption rate, condition, passenger capacity, fuel type and permitted drivers.

## Driving
- The driver must be at the same route node as the vehicle.
- The driver must own the vehicle, be explicitly permitted, or be a member of the household that owns it.
- A car-mode route must exist.
- Fuel use is calculated from route distance and the vehicle's configured millilitres-per-kilometre rate.
- Driver and vehicle move to the destination together; the simulation clock advances by the route duration.
- Weather can change travel time but does not change the prototype's distance-based fuel calculation.
- A vehicle with zero condition cannot be driven.

## Refueling
A permitted driver can purchase fuel from a person/business/treasury provider account. The price is configured in cents per litre, the amount in millilitres, and the transaction is recorded in the shared ledger. Refueling cannot exceed tank capacity.

## Persistence
Vehicle ownership, location, fuel, condition, fuel type and driver permissions are stored in schema v22. Schema v21 snapshots migrate to v22.

## Limits
Only fuel-powered motor vehicles are implemented. Electric vehicles, vehicle damage accumulation, servicing/maintenance, insurance, registration, parking, tolls, traffic congestion, collisions, passengers, vehicle interiors, trailers and vehicle purchase/sale contracts are not yet modeled. The fuel rates are prototype values.

## Acceptance criteria
- Only owners, permitted drivers or members of a vehicle-owning household can drive.
- Driver and vehicle must start at the same location.
- Driving requires a car-mode route and sufficient fuel.
- Fuel use is deterministic from distance and consumption rate.
- Refueling charges the driver and credits the provider.
- Tank capacity is enforced.
- Vehicle state survives save/load.
- Weather affects drive time without changing distance-based fuel use.
- The demo includes a car that can travel from a residence to the market.


## Wear and maintenance

Vehicle odometers now accumulate driven distance. Condition wear is accumulated across trips, with one condition point lost per 100 km in this prototype tuning model. Authorized owners/drivers can purchase condition restoration from a provider account; the repair payment uses the shared transaction ledger and condition cannot exceed 100. Odometer and fractional wear remainder persist in schema v24.
