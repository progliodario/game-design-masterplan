# Trespass Detection and Legal Incidents / Rilevamento intrusioni e incidenti legali

## Scope
The access-control prototype now distinguishes a denied interaction from a detected unauthorized-access incident. The player/NPC can attempt an action on a private or restricted interactable; the world resolves detection using abstract security and witness values.

## Detection model
- Each interactable has a security level from 0 to 100 and an optional location.
- Nearby NPCs at that location count as witnesses.
- Detection score = security level + 25 points per witness, capped at 100.
- A score of 50 or more creates an incident.
- Private access creates a trespass incident; restricted access creates a higher-severity unauthorized-entry incident.
- Fines are deterministic prototype amounts based on security level and access severity.

## Consequences
Detected incidents are persisted with person, target, type, severity, fine, witnesses, timestamp and status. A person can pay an open fine through the same transaction ledger used for the rest of the economy. Payment marks the incident paid; an insufficient balance leaves it open. An undetected attempt creates an event but no legal incident.

## Persistence
Legal incidents and their sequence counter are stored in schema v21. Schema v20 snapshots migrate to v21. Interactables persist security level and optional location.

## Limits
This is not a full legal simulation. It has no police patrol AI, dispatch, camera network, evidence collection, witness credibility, investigation, arrest, court hearings, sentencing, criminal records, prison, bail, lawyers, jurisdiction-specific laws or reputation system. Detection is deterministic and should be treated as prototype tuning, not a realistic probability model.

## Acceptance criteria
- Public access and owner access succeed without incidents.
- Unauthorized attempts can remain unnoticed when security and witness coverage are low.
- Higher security or nearby witnesses can detect an attempt.
- Restricted access has a distinct higher-severity incident.
- Fines are paid through the shared ledger and cannot be paid twice.
- Incidents survive save/load and preserve their counter.
