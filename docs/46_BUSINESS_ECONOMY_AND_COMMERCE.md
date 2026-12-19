# Business Economy and Commerce / Economia delle imprese e commercio

## Scope
The reference kernel now has persistent Product and Business entities. A business has a financial account, owner, sector, stock, selling prices, daily operating cost, reputation and operating status. The world has a treasury account for modeled supplier and operating-cost flows.

## Implemented transaction loop
1. Add products to a world catalogue.
2. Establish a business with starting capital and optional initial stock/prices.
3. Restock by transferring funds from the business account to a supplier account (treasury by default).
4. Sell products to a person; customer funds, business funds, inventory and the transaction ledger update atomically.
5. Link a Job to a business so completed work is paid from that business account.
6. At world midnight, charge each active business its daily operating cost once per date. If it cannot pay, it becomes insolvent and sales stop.
7. Save/load preserves catalogue, business accounts, inventory, status, settlement date and transactions.

Business status supports active, suspended, insolvent and closed. Closed entities cannot be reopened in place; insolvency recovery requires new capital and an explicit status change. Financial transfers use integer cents and reject insufficient funds before changing either balance.

## Limits
The current kernel does not yet model opening hours, staff capacity, supplier delivery delays, credit, taxes, rent contracts, dynamic demand, price elasticity, spoilage, customer queues, service jobs, business creation costs, ownership shares or liquidation. Initial business capital and stock in the demo are authored scenario data, not generated from a fully simulated investment system. The treasury is an aggregate counter, not a fully modeled public institution.

## Acceptance criteria covered by tests
- Sale changes customer balance, business balance and stock consistently.
- Failed purchases and restocks leave balances and stock unchanged.
- Stock cannot become negative.
- Business-linked payroll debits the employer business.
- Daily operating costs settle once per date; inability to pay triggers insolvency without a negative balance.
- Status controls sales availability.
- Product catalogue, balances, stock, treasury and ledger survive JSON round-trip.
- Schema v6 snapshots migrate to v7.
