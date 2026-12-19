# Housing Leases and Recurring Rent / Contratti di locazione e affitto ricorrente

## Scope
A Person can rent a residential Building through a persistent Lease. A lease records tenant, landlord financial account, monthly rent, deposit, start date, status, unpaid periods and outstanding arrears.

## Lifecycle
1. Create a lease for a residential building and a tenant.
2. Collect the agreed deposit immediately through the shared transaction ledger.
3. Assign the tenant to the rental building if they do not already live there.
4. At the start of each subsequent calendar month, charge one rent payment.
5. If the tenant cannot pay, record arrears and increment the missed-period counter.
6. After three consecutive missed periods, mark the lease defaulted.
7. The tenant can pay arrears partially or in full. Clearing all arrears restores the lease to active unless it was terminated.

Landlords can be people, businesses or the aggregate treasury account. Monthly settlement is idempotent for a given lease and calendar month.

## Persistence
Leases, deposits, landlord accounts, status, arrears, settlement month and lease counter are saved in schema v14. Schema v13 snapshots migrate to v14.

## Limits
The current kernel does not automatically evict tenants or run legal proceedings. Utility meters can bill the tenant or landlord separately according to a configured responsible account. It does not yet support property purchase, mortgages, rent negotiation, shared co-tenancy, lease renewal, fixed-term expiry, deposit escrow/refunds, landlord maintenance, utility bills, taxes, insurance or rental market pricing. A defaulted lease leaves the tenant assigned to the building until a future housing-resolution system handles the outcome.

## Acceptance criteria
- Deposit is transferred before a lease is created; failed deposit payment leaves the tenant without a new lease/home assignment.
- A tenant cannot hold multiple non-terminated leases.
- Rent is charged once at the beginning of each month after the lease start month.
- Insufficient funds create arrears rather than negative balances.
- Three missed monthly payments trigger default status.
- Partial and full arrears payments update the outstanding balance correctly.
- Person and business landlord accounts receive payments.
- Lease state survives save/load.
- The demo district gives Marta a residential lease with a deposit and recurring rent.
