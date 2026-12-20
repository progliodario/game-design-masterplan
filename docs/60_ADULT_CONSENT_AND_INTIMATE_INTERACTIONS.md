# Adult Consent and Intimate Interaction Boundaries / Consenso adulto e limiti delle interazioni intime

## Scope
The reference kernel supports a consent workflow for abstract, non-explicit affection interactions. Both participants must be adults (18+). No intimate interaction is completed merely because it was requested.

## Workflow
1. An adult requests an interaction category: affection, kiss or intimate contact.
2. The recipient receives a pending ConsentRequest.
3. Only the recipient can accept or decline.
4. Either participant can withdraw a pending or accepted request.
5. An accepted request can be completed once by the original requester.
6. Requests expire after 30 simulated minutes.
7. Physical categories (kiss/intimate contact) require an in-person channel and co-location. Abstract affection can also use phone or online channels.

The interaction updates directional affection values and emits causal events. It does not force a romance, partnership or exclusivity label.

## Boundaries
- Requests involving a person under 18 are rejected.
- Declined, withdrawn, expired or already completed requests cannot be completed.
- In-person completion requires participants to remain co-located.
- Consent is specific to one request and one interaction category; it is not treated as blanket or permanent permission.

## Persistence
Consent requests, status, participants, expiry timestamps and the request counter are stored in schema v20. Schema v19 snapshots migrate to v20.

## Limits
This is an abstract consent state machine, not a depiction of sexual acts. It does not yet model nuanced boundaries, revocable ongoing consent during a long interaction, intoxication/incapacity, power imbalances, relationship-specific preferences, public/private venue norms, cultural reactions, pregnancy or contraception, or a full romance system.

## Acceptance criteria
- Both participants must be adults.
- Only the recipient can accept or decline.
- Either participant can withdraw before completion.
- Requests expire after the configured simulated duration.
- Physical interaction requires co-location.
- A completed request cannot be reused.
- Consent does not automatically establish a romantic relationship label.
