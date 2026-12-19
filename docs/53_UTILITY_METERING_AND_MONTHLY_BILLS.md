# Utility Metering and Monthly Bills / Contatori e bollette mensili

## Scope
A residential or commercial building can have utility accounts such as electricity, water, gas, internet or waste collection. Each account defines a provider financial account, a responsible payer, a tariff in integer cents per unit, accumulated usage in milliunits, arrears and service status.

## Lifecycle
1. Add a UtilityAccount for a building and select the provider and responsible financial accounts.
2. Simulation systems record usage in milliunits (1,000 milliunits = 1 unit).
3. At the start of each calendar month, the kernel calculates the bill from usage and tariff.
4. The responsible account pays the current bill plus outstanding arrears if sufficient funds exist.
5. If payment fails, the amount becomes arrears. Three unpaid billing periods disconnect the service.
6. The responsible account can pay arrears partially or in full. Clearing all arrears reconnects the service.
7. Disconnected accounts reject further usage until reconnected.

Utility providers can be people, businesses or the aggregate treasury. Billing is idempotent per account and calendar month. Monthly rent is settled before utility bills, so the two expenses compete for the household's available money in a deterministic order.

## Persistence
Utility account balances, usage, tariffs, arrears, status and last billed month are stored in schema v15. Schema v14 snapshots migrate to v15.

## Limits
Usage is currently recorded by explicit simulation calls. Appliances, heating systems, water fixtures, network infrastructure, dynamic tariffs, meter faults, service-provider outages, deposits, reconnection fees and time-of-use pricing are not yet modeled. The current disconnection rule is a prototype threshold, not a jurisdiction-specific legal policy.

## Acceptance criteria
- Metered usage produces the expected integer-cent bill.
- Bills are settled only once per month.
- Insufficient funds create arrears without negative balances.
- Three missed bills disconnect the account.
- Partial and full arrears payments update balances and reconnect when cleared.
- Business providers receive payments through the same ledger.
- Utility account state survives save/load.
- The demo district records and bills Marta's electricity usage.
