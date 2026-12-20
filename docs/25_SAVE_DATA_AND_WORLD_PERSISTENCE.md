# Save Data and World Persistence / Salvataggi e persistenza del mondo

**Status:** PROPOSED — persistence contract and recovery strategy.

## 1. Persistence principle

The save system stores authoritative simulation state, not rendered actors or transient frame data. Stable entity IDs connect the player, NPCs, buildings, businesses, vehicles, objects, relationships, event history and world state.

## 2. Save composition

A save may contain:
- save metadata and schema version;
- world seed and generator versions;
- world clock and calendar;
- player identity, appearance, needs, skills and inventory;
- persistent NPC records;
- relationship and family graph;
- property, access and business state;
- economy ledgers and transactions;
- changed objects and environment overlays;
- important event history;
- active region and player location;
- settings relevant to the save.

Do not serialize static authored content repeatedly. Store references and compact deltas.

## 3. Save slots

Required:
- multiple named manual slots;
- periodic autosave;
- clear save timestamps and preview metadata;
- last-known-good recovery;
- safe handling of interrupted writes.

The exact number of slots and autosave interval remain configurable design decisions to be tested for storage cost and usability.

## 4. Atomic save procedure

Proposed sequence:
1. capture a consistent simulation snapshot at a safe point;
2. serialize to a temporary file;
3. flush and close;
4. validate size, schema and checksum;
5. promote temporary snapshot to the new committed save;
6. retain prior known-good snapshot until promotion is verified;
7. update slot metadata only after successful commit.

Platform-specific filesystem behaviour must be tested. Never assume a write succeeded merely because a UI action was initiated.

## 5. Versioning and migrations

Every save has a schema version. Migration code must:
- identify source and target versions;
- validate required fields;
- supply explicit defaults only where safe;
- preserve unknown optional data where possible;
- write a migrated copy before replacing the original;
- retain rollback capability;
- log migration warnings.

If a migration cannot safely preserve state, keep the original and explain the incompatibility rather than silently destroying it.

## 6. Consistency and transactions

Important multi-system operations should be committed consistently. Example: purchasing a property must update payment, ownership, access and transaction history as one logical operation. If any required step fails, the operation must roll back or enter a recoverable pending state.

## 7. Save privacy and security

Saves are local by default. Do not upload personal data or require online accounts. Avoid storing unnecessary real-world personal information. If user-generated names or text are stored, treat them as untrusted input for display and file handling.

## 8. Failure testing

Test:
- force-close during serialization;
- power loss or process termination during promotion;
- low storage;
- corrupted newest snapshot;
- missing optional content;
- invalid entity references;
- older schema migration;
- repeated save/load and region transitions;
- interrupted multi-system transaction.

## 9. Acceptance tests

- a failed save never replaces the last known-good state;
- all persistent entities retain stable IDs;
- transactions do not duplicate or partially apply;
- manual slots remain independent;
- autosave status is accurately reported;
- migration preserves supported state and can roll back;
- world continuity survives region unload and app restart.


## Reference SaveStore durability note

The engine-independent Python reference SaveStore flushes and fsyncs the temporary save file before atomic replacement. On POSIX it now also fsyncs the containing directory after `os.replace`, so the directory-entry update is explicitly requested to reach durable storage. The Windows standard-library path currently performs file fsync and atomic replacement but has no equivalent portable directory-fsync implementation. A directory-fsync error is surfaced to the caller after replacement; the file may already be visible, so the caller must treat the durability outcome as uncertain and re-inspect the slot rather than assuming rollback. This is an incremental reference-kernel improvement, not proof of power-loss safety on any target device.
