# Personal Inventory and Consumable Products / Inventario personale e prodotti consumabili

## Scope
Purchases now add physical product quantities to the customer's personal inventory. Product definitions can specify deterministic relief values for daily needs such as hunger, thirst and hygiene. A person can consume an item from their inventory; the quantity is removed and the configured need values are applied, bounded at zero.

## Flow
1. A retail sale transfers money to the business and reduces store stock.
2. The purchased quantity is added to the customer's inventory.
3. The person later consumes a quantity they actually possess.
4. Inventory decreases and each configured need is reduced by the product's relief value multiplied by the consumed quantity.
5. The event history records the consumption; need changes are also recorded through the existing needs system.

Products without need effects can still be purchased and consumed as ordinary objects. The system uses need-relief values as prototype tuning data, not nutritional or medical claims.

## Persistence
Personal inventory is stored on Person. Product need-relief data is stored in the product catalogue. Schema v11 persists both; schema v10 snapshots migrate to v11. Load-time validation rejects unknown product IDs and negative inventory quantities.

## Limits
This is not yet a full item-instance or equipment system. It does not model item condition, durability, freshness, expiry, spoilage, cooking, recipes, packaging, weight, carrying capacity, container storage, equipment slots, theft/loss, or per-person inventory transfer. Need effects are simple deterministic values and do not model physiology or nutrition.

## Acceptance criteria
- A successful purchase adds the purchased quantity to the customer's inventory.
- A failed purchase changes neither money, store stock nor customer inventory.
- Consumption requires sufficient owned quantity.
- Need relief is bounded and proportional to consumed quantity.
- Products without effects do not change needs.
- Inventory and product effects survive save/load.
- The sample district demonstrates buying groceries and consuming them to reduce hunger.
