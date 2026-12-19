# Save Slots, Autosave and Recovery / Slot, autosalvataggio e ripristino

## Scope
The engine-independent prototype now includes a file-based SaveStore for local world snapshots. It supports named manual slots, rotating autosaves, SHA-256 checksums and one previous-generation backup per slot.

## File format
Each slot is stored as a JSON envelope containing:
- envelope format version;
- monotonically increasing slot generation;
- save timestamp;
- SHA-256 checksum of the canonical world snapshot;
- versioned world snapshot data.

The checksum is computed from canonical JSON with stable key ordering. Loading verifies the checksum before passing the snapshot to World.from_json, which performs schema migration and reference validation.

## Atomicity and recovery
- New files are written to a temporary file in the same directory.
- The file is flushed and fsynced before atomic replacement.
- Before a valid primary slot is replaced, its previous generation is copied to a backup file.
- If the primary is corrupt or missing, load attempts the backup.
- If neither copy validates, SaveIntegrityError is raised instead of silently loading partial data.
- Slot IDs are restricted to safe letters, digits, underscores and hyphens.

## Autosaves
SaveStore.autosave rotates autosave-1 through autosave-N, preserving both primary and backup files, then writes the newest world into autosave-1. Retention is configurable from one to ten slots.

## Limits
This is local filesystem persistence, not cloud sync. Encryption, multi-process locking, cross-device synchronization, conflict resolution, platform-specific storage permissions, save thumbnails, compression, migration UI and engine-level loading screens are not yet implemented.

## Acceptance criteria
- Manual slots load independently.
- Overwriting increments the generation and preserves a backup.
- Modified snapshot data fails checksum validation.
- A corrupt or missing primary recovers from a valid backup.
- Corrupt primary and backup files raise an explicit integrity error.
- Autosaves rotate in chronological order and obey the retention limit.
- Slot IDs cannot escape the configured save directory.
