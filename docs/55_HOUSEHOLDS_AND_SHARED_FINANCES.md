# Households and Shared Finances / Nuclei abitativi e finanze condivise

## Scope
A Household is a flexible living and financial group associated with a residential building. It is not a fixed family model: it can contain one person, partners, relatives, roommates, chosen family or other co-residents. Membership and shared finances are separate from relationship labels.

## Membership
- A household has a name, residential building, organizer and one or more members.
- A person can belong to at most one household at a time.
- Members must live in the household's building; new members are assigned there if they do not already have a home.
- The organizer can add/remove members and transfer the organizer role to another member.
- Removing membership does not automatically evict the person from the building; housing and household membership are distinct systems.

## Shared account
- Members can contribute money to the shared household balance.
- The organizer can withdraw shared funds.
- Any member can authorize a shared expense, subject to available funds.
- Utility accounts can use the household account as the responsible payer, so shared electricity/water bills draw from pooled funds.
- Household transfers use the same transaction ledger as personal and business accounts.

## Persistence
Person-to-household references, membership, organizer, building and shared funds are saved in schema v17. Schema v16 snapshots migrate to v17.

## Limits
The first version has one organizer and a single shared balance. It does not yet support multiple organizers, contribution schedules, expense approval rules, member-specific shares, child/guardian roles, co-tenancy on leases, household dissolution, inheritance, family relationship graphs or complex shared-property ownership. It does not assume that household members are married or related.

## Acceptance criteria
- Single-person and multi-person households are both valid.
- A person cannot join two households simultaneously.
- Members can contribute to shared funds; only the organizer can withdraw.
- Members can authorize shared expenses.
- Household accounts can pay utility bills.
- Adding/removing members updates both household and person references.
- Save/load preserves membership and balances.
- The demo includes a two-person household and a single-person household.
