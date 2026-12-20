# Access Permissions and Object Interactions / Permessi di accesso e interazioni con gli oggetti

**Status:** PROPOSED — first executable interaction rules.

## 1. Access is contextual
An object or space has an access level: public, private or restricted. Ownership and explicit permissions can grant access. Access is checked for each attempted interaction; it is not inferred from friendship, relationship status or proximity.

## 2. Interactable state
An interactable has a stable ID, display name, type, access level, optional owner and persistent state. State can include open/closed, active/inactive, condition and other type-specific fields.

## 3. Supported prototype verbs
The reference kernel currently validates inspect, use, open, close, activate and deactivate. This is intentionally a small shared vocabulary. Future verbs should be data-driven and require explicit preconditions and state transitions.

## 4. Outcomes
A permitted action changes only the relevant target state and emits a causal event. A denied action records the access-policy outcome without revealing hidden implementation details. The prototype does not implement real-world bypass techniques.

## 5. Permissions
Owners or authorized systems may grant explicit access. Permissions are saved and validated against known interactables. Revocation, temporary access windows, keys, credentials and institutional authority remain future extensions.

## 6. Player knowledge
The simulation may know that a target is restricted while the player character does not know the reason. Player feedback must reveal only information the character could reasonably infer.

## 7. Acceptance tests
- public targets can be interacted with;
- private targets deny unauthorized users;
- explicit permission changes the outcome;
- owner access works;
- unsupported verbs fail without state mutation;
- target state and permissions survive save/load;
- denied attempts generate traceable events.


## Detected unauthorized access

The reference kernel adds an optional `attempt_access` path on top of ordinary access permissions. If a private/restricted interaction is denied, the system computes a deterministic detection score from the interactable's security level and nearby witnesses. A detected attempt creates a persistent trespass/unauthorized-entry incident with an abstract fine. The person can pay the fine through the shared transaction ledger. This is a game-system model, not real-world guidance.
