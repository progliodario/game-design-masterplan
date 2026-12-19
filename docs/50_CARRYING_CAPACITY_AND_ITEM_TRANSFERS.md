# Carrying Capacity and Person-to-Person Item Transfers / Capacità di carico e trasferimento oggetti

## Scope
People now have a configurable carrying capacity measured in grams. Product definitions can specify an item weight. The kernel calculates carried weight from personal inventory and the product catalogue.

## Rules
- Retail purchases are rejected before payment if the resulting inventory would exceed the customer's carrying capacity.
- A person can transfer an owned product quantity to another person.
- Transfers require sufficient source inventory and enough free capacity at the recipient.
- Item transfers do not create or destroy money; both inventories update together and a causal event records the participants, product and quantity.
- Consumption removes inventory quantity and therefore reduces carried weight.
- Snapshot validation checks product references, non-negative quantities and total weight against capacity.

Legacy products default to zero grams until content authors provide a weight. The demo groceries and repair kits have explicit authored weights.

## Limits
There is not yet a full equipment or storage system. Backpacks, vehicle trunks, item condition, durability, volume, stack limits, encumbrance effects on movement, theft, dropping objects and multi-item barter are future work. Weight is a simple mass constraint, not a complete physical carrying model.

## Acceptance criteria
- Overweight purchases fail without charging the customer or reducing store stock.
- Person-to-person transfers preserve total item quantity.
- A transfer cannot exceed recipient capacity.
- Missing source items cannot be transferred.
- Inventory weight is derived from product quantity and unit weight.
- Save/load preserves personal inventory, carry capacity, storage containers and their access permissions.
