# Age, Life Stages and Family Links / Età, fasi della vita e legami familiari

## Scope
People now have a date of birth and a life-stage label. Age is calculated against the current simulated world date. At midnight, the world checks whether a person crossed a life-stage boundary and records a causal event.

## Life stages
- Infant: under 2
- Child: 2-12
- Teen: 13-17
- Adult: 18-64
- Elder: 65+

These are prototype content bands, not a medical or legal definition for every jurisdiction.

## Family links
Family links are directed and independent from household membership. Supported link types include parent, guardian, adoptive parent, step-parent, sibling, partner, spouse, chosen family, caregiver, dependent and extended relative. This permits many family configurations without forcing every co-resident to be related.

Safety/consistency constraints:
- Partner and spouse links require both people to be at least 18.
- Parent, adoptive-parent and step-parent links require a minimum age difference of 16 years.
- Guardian links require an adult guardian.
- Links can be ended by either participant; the historical record remains available as an inactive link.

## Persistence
Person birth dates/life stages and directed FamilyLink records are stored in schema v19. Schema v18 snapshots migrate to v19.

## Limits
The prototype does not yet simulate birth, pregnancy, fertility, child development, school progression, guardianship law, custody, adoption procedures, inheritance, aging-related health, death, grief or multigenerational genealogy. Family links are relationship records, not a complete family-life simulator.

## Acceptance criteria
- Age respects whether the birthday has occurred in the current year.
- Life-stage transitions are recorded at the correct simulated date.
- Partner/spouse links cannot involve minors.
- Parent and guardian links enforce age constraints.
- Household membership and family links remain separate.
- Directed family links can represent chosen and adoptive relationships.
- Links and counters survive save/load without identifier collisions.


Partner/spouse family links require both people to be adults. The separate consent-request system also requires both participants to be adults before an affection request can be created.
