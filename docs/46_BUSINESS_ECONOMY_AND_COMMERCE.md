# Business Economy and Commerce / Economia delle imprese e commercio

## Scope
The reference kernel now has persistent Product and Business entities. A business has a financial account, owner, sector, stock, selling prices, weekly opening hours, daily operating cost, reputation and operating status. The world has a treasury account for modeled supplier and operating-cost flows.

## Implemented transaction loop
1. Add products to a world catalogue.
2. Establish a business with starting capital and optional initial stock/prices.
3. Restock manually or configure a reorder threshold, target stock, unit cost, supplier account and delivery delay.
4. Reorder policies pay the supplier when triggered, create an in-transit purchase order and add stock only when simulated time reaches the delivery time.
5. Sell products to a person; customer funds, business funds, inventory and the transaction ledger update atomically. Sales can trigger automatic replenishment when stock reaches the reorder point.
6. Configure weekly opening hours, including overnight intervals; customer purchases are refused while closed.
7. Link a Job to a business so completed work is paid from that business account.
8. At world midnight, charge each active business its daily operating cost once per date. If it cannot pay, it becomes insolvent and sales stop.
9. Save/load preserves catalogue, business accounts, inventory, status, settlement date and transactions.

Business status supports active, suspended, insolvent and closed. Closed entities cannot be reopened in place; insolvency recovery requires new capital and an explicit status change. Registered owners can invest or withdraw capital, and the same ledger records business-to-business supplier payments.

Opening hours are stored per weekday and can cross midnight. An empty weekly schedule means no opening-hour restriction in this prototype. Financial transfers use integer cents and reject insufficient funds before changing either balance.

## Limits
The current kernel does not yet model supplier production, route-based delivery, partial shipments, supplier reliability, credit, taxes, rent contracts, dynamic demand, price elasticity, spoilage, general customer queues, advanced service quality, business creation costs, ownership shares or liquidation. Initial business capital and stock in the demo are authored scenario data, not generated from a fully simulated investment system. The treasury is an aggregate counter, not a fully modeled public institution.

## Acceptance criteria covered by tests
- Sale changes customer balance, business balance and stock consistently.
- Failed purchases and restocks leave balances and stock unchanged.
- Stock cannot become negative.
- Business-linked payroll debits the employer business.
- Daily operating costs settle once per date; inability to pay triggers insolvency without a negative balance.
- Status and weekly opening hours control sales availability, including overnight hours.
- Owners can inject capital to recover an insolvent business; closed businesses remain permanently closed.
- Product catalogue, balances, stock, reorder policies, in-transit deliveries, treasury and ledger survive JSON round-trip.
- Service catalogues, prepaid bookings, service progress, material use, cancellations and refunds are persisted.
- Schema v6 snapshots migrate to v7.
