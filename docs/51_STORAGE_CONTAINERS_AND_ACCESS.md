# Storage Containers and Access Permissions / Contenitori e permessi di accesso

## Scope
The world now supports persistent storage containers located inside buildings. Each container has an owner, a mass capacity, an inventory and an access policy.

## Access policies
- **Private:** only the owner can store or retrieve goods.
- **Public:** any person can access the container.
- **Restricted:** the owner and explicitly granted people can access it.
The owner can change the policy and grant or revoke access. Non-owners cannot modify access permissions.

## Inventory operations
- Store: move an owned product quantity from a person's inventory into the container.
- Retrieve: move a product quantity from the container into a person's inventory.
- Both operations validate source quantity and destination capacity before changing either inventory.
- Product weights are counted in grams. A container cannot exceed its capacity; a person cannot retrieve goods beyond their carrying capacity.
- Container contents, owner, location, access level and grants persist in JSON snapshots.

## Persistence
Storage containers are stored in the world snapshot under schema v13. Schema v12 snapshots migrate to v13 with an empty container collection.

## Limits
Containers currently belong to a building and have a single person owner. The prototype does not yet include portable bags, vehicle trunks, multiple co-owners, locks/keys, break-ins, damage, item condition, volume limits, nested containers, or automated household organization. Public/restricted access is an abstract permission model; physical locks and animations are not implemented.

## Acceptance criteria
- Private, public and restricted access behave differently.
- Only owners can change permissions.
- Grants can be added and revoked.
- Storage and retrieval move quantities without duplication or loss.
- Capacity is enforced on both container and person.
- Container contents and permissions survive save/load.
- The demo district includes a private pantry in Marta's home.
