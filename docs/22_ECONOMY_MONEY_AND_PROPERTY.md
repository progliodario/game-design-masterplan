# Economy, Money and Property / Economia, denaro e proprietà

**Status:** PROPOSED — layered economic simulation.

## 1. Economic design goal

The economy should create credible constraints and opportunities without simulating every physical good at microscopic detail. It must connect individual choices to employers, businesses, services and regional conditions.

## 2. Economic layers

### Individual
- cash and account balances;
- income, wages and transfers;
- recurring expenses;
- purchases, refunds and debts;
- savings and financial commitments;
- inventory and owned assets.

### Household
- shared expenses and contributions;
- rent or mortgage obligations;
- utilities, food and maintenance;
- caregiving costs and shared resources;
- individual versus joint ownership.

### Business
- revenue, costs and cash flow;
- staffing and wages;
- supplier relationships;
- stock categories and service capacity;
- rent, utilities, maintenance and compliance;
- pricing and customer demand.

### District and region
- employment and vacancies;
- supply and demand;
- service availability;
- transport and logistics;
- price indices and economic shocks;
- institutional spending and public services where included.

## 3. Money and transaction ledger

All money changes should be recorded as transactions with:
- unique ID;
- payer and recipient;
- amount and currency;
- timestamp;
- reason/category;
- related purchase, wage, bill or contract;
- status and reversal reference where applicable.

Balances should be derived or reconciled against the ledger. Prevent duplicate payments after retries or save/load. Currency formatting and localization must be data-driven.

## 4. Prices and inflation abstraction

Prices can vary with:
- supply and demand;
- business costs;
- location and competition;
- seasonality;
- quality and scarcity;
- regional economic conditions.

Do not apply random price changes without causes. The initial prototype can use a small stable price catalogue; later expansions can introduce local variation and inflation models.

## 5. Banking, debt and financial services

Potential systems:
- accounts and cash;
- transfers and card payments;
- recurring payments;
- loans, interest and repayment schedules;
- credit eligibility and risk;
- savings products;
- fraud and disputes as abstract institutional events.

These are long-term systems. The first slice only needs a reliable wallet/account ledger and basic transactions. Do not create real-world financial integrations.

## 6. Property lifecycle

Property records should distinguish:
- owner(s);
- tenant(s) and lease terms;
- occupants and household membership;
- access rights;
- value and condition;
- utility and maintenance state;
- shared ownership and disputes;
- sale, rental and transfer history.

Buying, renting, inheriting, sharing or leaving a property should update both financial and legal state. Do not conflate ownership with permission to enter every room or use every object.

## 7. Housing and recurring costs

Housing can include rent, deposits, utilities, repairs, taxes/fees where modeled, insurance and furnishings. Costs must be communicated before commitments where the character could reasonably know them. Avoid surprise unavoidable debt from hidden mechanics.

## 8. Inventory and ownership

Objects may be:
- carried;
- stored in personal inventory;
- stored in a household or business;
- placed in a world location;
- owned by another person or institution;
- rented, borrowed or temporarily assigned.

Track individual instances only when identity or persistence matters. Common low-value stock can use aggregate quantities.

## 9. Economic causality

Example: local construction demand rises → contractor vacancies appear → workers travel and earn wages → household spending changes → retail demand shifts → business stock and staffing adjust. Each link should be traceable and bounded to avoid runaway feedback loops.

## 10. Exploit and stability testing

Test:
- duplicate transaction attempts;
- save/load during a payment;
- negative balances and debt limits;
- business insolvency and recovery;
- infinite buy/sell loops;
- price oscillation;
- stock creation without suppliers;
- property ownership duplication;
- currency precision and rounding.

## 11. Acceptance tests

- every transaction has a unique auditable record;
- save/load never duplicates money changes;
- household and individual accounts remain distinct;
- property and access rights are evaluated separately;
- business ledgers reconcile;
- prices have explainable drivers;
- economy remains within configured stability bounds during long simulation runs.
