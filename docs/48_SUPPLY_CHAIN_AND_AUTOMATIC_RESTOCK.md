# Supply Chain and Automatic Restocking / Filiera e riordino automatico

## Scope
Businesses can define an automatic inventory policy per product. A policy contains a reorder point, target stock, unit purchase cost, supplier financial account and simulated delivery delay.

## Lifecycle
1. A sale reduces stock.
2. If remaining stock is at or below the reorder point, the business checks whether an order for that product is already in transit.
3. If no order is active, it calculates the quantity required to reach target stock.
4. The business pays the supplier immediately through the shared ledger. Insufficient capital produces a failure event and does not create an order.
5. A persistent RestockOrder is created with an exact simulated delivery timestamp.
6. When the world clock reaches that timestamp, stock is added and the order becomes delivered.
7. Further sales do not create duplicate orders while the first shipment is in transit.

The supplier can be the aggregate treasury or another Business account. Order payment and delivery are separate events: the business pays when ordering, but inventory only arrives after the modeled delay.

## Persistence
Policies live on the Business entity. Restock orders, payment transaction IDs, delivery timestamps, statuses and counters are included in schema v10. Schema v9 snapshots migrate to v10.

## Limits
The current model assumes the supplier can fulfil the full quantity. It does not simulate supplier production capacity, supplier inventory, delivery vehicles, transport routes, weather disruptions, partial shipments, loss/damage, customs, dynamic wholesale prices or supplier reliability. Delivery delay is a configured number of simulated minutes rather than a route-derived ETA.

## Acceptance criteria
- A sale at or below the reorder point creates at most one in-transit order per business/product.
- The supplier is paid immediately; the inventory does not increase until delivery.
- Delivery happens at the configured simulated time.
- Insufficient business capital creates a causal failure event without a negative balance or false order.
- Supplier business accounts receive the payment correctly.
- Orders and policies survive JSON save/load and resume delivery after restoration.
