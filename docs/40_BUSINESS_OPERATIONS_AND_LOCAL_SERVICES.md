# Business Operations and Local Services / Imprese e servizi locali

**Status:** PROPOSED — business simulation framework.

## 1. Business as a persistent entity
A business has identity, premises, operating status, opening hours, staff, services, stock categories, suppliers, prices, costs, reputation and financial history. Its visual storefront is not the authoritative business state.

## 2. Service catalogue
Each service definition should include:
- service ID and category;
- customer eligibility and opening conditions;
- time and resource requirements;
- price or pricing rule;
- staff qualification;
- quality and capacity;
- output/result and follow-up obligations.

## 3. Operations loop
1. Open according to schedule and local conditions.
2. Check staffing, equipment and stock.
3. Receive demand from customers or contracts.
4. Queue and prioritize service work.
5. Deliver goods or service.
6. Record payment, costs and customer feedback.
7. Restock, maintain and close.

The first version can aggregate background customers and stock. Detailed individual customer simulation is reserved for nearby or important interactions.

## 4. Staffing
Staff have contracts, qualifications, shifts, wages, availability and relationships. A business should not provide unlimited service when understaffed or closed. NPC work schedules and travel must agree with workplace occupancy.

## 5. Stock and suppliers
Use stock categories and quantities where exact item identity is not important. Track individual instances only for unique, owned or persistent objects. Supplier deliveries, shortages and price changes should have causes and event records.

## 6. Demand and reputation
Demand may depend on location, time, service quality, price, competition, weather and local events. Reputation is contextual information held by customers and communities, not a single universal score.

## 7. Player entrepreneurship
Long-term options may include self-employment and ownership. Starting a business should require some combination of capital, premises, equipment, qualifications and regulatory eligibility, depending on the fictional world rules. Do not make business ownership the only viable success route.

## 8. Acceptance tests
- business state persists independently of rendered storefront;
- opening hours and staffing constrain service availability;
- stock cannot become negative without an explicit rule;
- payments and operating costs reconcile;
- service quality reflects skill and resource inputs;
- demand changes have traceable causes;
- business state remains coherent after save/load and region streaming.
