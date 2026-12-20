# Relationships, Family and Life Stages / Relazioni, famiglia e fasi della vita

**Status:** PROPOSED — expanded social-life design.

## 1. Social graph, not relationship labels

A character can have many overlapping bonds with another person: neighbour, coworker, friend, relative, mentor, romantic partner, collaborator or rival. Do not force these into one exclusive label. Each person maintains their own perspective; the relationship can be asymmetric.

## 2. Relationship dimensions

Possible independent dimensions:
- familiarity and shared history;
- trust and reliability;
- affection and affinity;
- respect and admiration;
- tension, conflict and resentment;
- attraction where relevant;
- reciprocity and perceived reciprocity;
- expectations and commitments;
- personal boundaries and consent;
- visibility and who knows about the relationship.

Use bounded data with clear meanings. Avoid turning a complex relationship into one “relationship score”.

## 3. Relationship lifecycle

A bond may form, deepen, weaken, change category, become inactive, resume or end. Important transitions should have causes: shared experiences, support, neglect, conflict, promises, betrayal, distance, changing priorities or new information.

Relationships are not guaranteed outcomes. NPCs have agency and can decline, disagree, leave or set boundaries. The player can also decline any interaction.

## 4. Family and kinship graph

Support overlapping networks rather than one mandatory household model:
- biological and adoptive kinship;
- legal parent/guardian relationships;
- step and blended families;
- multiple households and shared care;
- extended and multigenerational families;
- chosen family and non-biological care networks;
- siblings, partners, relatives and dependants living apart;
- single-person households and people who choose not to have children.

No family structure is treated as inherently superior. Remaining single or childfree is a complete life path, not a failure state.

## 5. Caregiving and household life

Care can be provided by relatives, partners, friends, guardians, paid workers or community networks. Model commitments, availability, distance, resources, trust and fatigue. Household membership and family membership are separate concepts: people can be family without sharing a home, and housemates need not be family.

## 6. Life stages

A long-term roadmap may include childhood, adolescence, adulthood and older age, but the exact playable age range and portrayal require explicit content and safety design. For early prototypes, focus on adult characters and adult life systems. If younger life stages are later included, they require age-appropriate activities, strict separation from sexual content, safeguarding and careful review.

## 7. Intimacy and consent

Consent is specific, informed, current and revocable. Relationship status, past intimacy, cohabitation or marriage never substitutes for consent. Intimate sexual content is adult-only. Public/private context is evaluated through venue rules, local law, social expectations and individual preferences without a universal morality meter.

## 8. Family events and persistence

Potential events include moving in/out, partnership changes, caregiving changes, birth, adoption, guardianship, separation, inheritance and bereavement. Their depth and inclusion should be phased. Every event needs explicit cause, participants, legal/social context, state changes and save/load tests.

## 9. Acceptance tests

- overlapping relationships persist without overwriting each other;
- each participant can hold a different view of the same bond;
- family graph supports multiple households and chosen-care links;
- household membership is not confused with kinship;
- consent and boundaries are checked for each relevant interaction;
- a player can choose not to form a family without systemic penalty;
- major social events survive save/load and generate traceable history.


## Implemented age and family-link subset

Person now stores a date of birth and life-stage label. The world computes age at its current date and updates life stage at midnight, emitting a causal transition event. Supported stages are infant, child, teen, adult and elder. Directed family links include parent, guardian, adoptive parent, step-parent, sibling, partner, spouse, chosen family, caregiver, dependent and extended relative. Partner/spouse links require both people to be adults; parent links enforce a minimum age gap. Household membership remains separate from family relationships.
