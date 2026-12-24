# Save Slots, Autosave and Recovery / Slot di salvataggio, autosalvataggio e recupero

**Status:** IMPLEMENTED in the engine-independent Python reference prototype; production integration and platform qualification remain OPEN.  
**Scope:** local file persistence in `prototype/reference_sim/src/lifesim/save_store.py`. This specification describes the current code, not a promise of production-grade crash safety.

## 1. Goals / Obiettivi

- Keep multiple independent manual save slots.
- Create rotating local autosaves without overwriting every previous recovery point.
- Detect malformed or modified save data before loading it.
- Recover from a damaged or missing primary file when a valid previous-generation backup exists.
- Reject unsafe slot identifiers that could escape the configured save directory.
- Keep world snapshot migration separate from the outer save-file envelope.

## 2. File layout / Struttura dei file

For a configured save directory, a slot named `manual-1` uses:

| File | Meaning |
|---|---|
| `manual-1.json` | Current primary save |
| `manual-1.json.bak` | One previous valid generation, when available |
| `autosave-1.json` … `autosave-N.json` | Rotating autosave generations |
| `*.tmp` | Temporary file used during an in-progress atomic replacement |

Manual slots are independent. Autosave names are reserved by convention, not by a separate storage namespace.

## 3. Slot identifiers and path safety / Identificatori e sicurezza dei percorsi

A slot ID must match `[A-Za-z0-9_-]{1,48}`. Empty strings, path separators, dots, whitespace and longer identifiers are rejected. The same validation is applied to reading, writing and deleting slots. Slot IDs are case-insensitive across platforms: the spelling used when first creating a slot is preserved, and later lookup, overwrite and deletion resolve that same slot regardless of letter case. Distinct existing names that collide under case-folding are rejected by path operations and shown as `case_conflict` in `list_slots()` rather than being silently overwritten. Windows reserved device names (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9` and `LPT1`–`LPT9`) are rejected even when the code runs on Linux, so a save directory remains portable to Windows.

This prevents callers from using a slot ID such as `../outside` to construct a path outside the configured save directory. It does not replace operating-system permissions or protection of the save directory itself.

## 4. Save envelope and integrity / Busta di salvataggio e integrità

The outer JSON envelope currently uses `format_version = 1` and stores:
- `generation`: monotonically increasing generation number for that slot;
- `saved_at`: UTC timestamp from the host clock;
- `checksum`: SHA-256 digest of the canonicalized world snapshot;
- `world`: the world snapshot, including its own independent `schema_version`.

Canonicalization sorts object keys and uses compact UTF-8 JSON before hashing. Loading recomputes the digest and compares it with the stored checksum using a constant-time comparison. A valid checksum detects accidental modification or corruption; it is not a digital signature and does not protect against a malicious party who can rewrite both data and checksum. Before loading the world, the envelope validator requires `format_version` to be an actual integer (not a boolean or float) equal to the supported version, `generation` to be a positive integer (not a boolean), and `saved_at` to be a parseable timezone-aware UTC ISO timestamp. Invalid metadata makes the save invalid and allows the normal backup-recovery path to run.

The current world snapshot schema is v28. `World.from_json` applies sequential migrations from supported older schemas before validating references. The save envelope version and world schema version serve different purposes and must not be conflated.

## 5. Atomic write and backup rotation / Scrittura atomica e backup

The primary save is serialized to a temporary file in the same directory. The implementation flushes the file, calls `fsync` on its file descriptor, closes it and replaces the target with `os.replace`. A temporary file is cleaned up in a `finally` block.

Before replacing a primary file, the implementation validates it. If it is valid, it copies it to a temporary backup and atomically replaces the previous `.bak`. An invalid primary is not promoted over a valid backup. The next generation number is selected from the highest valid primary or backup generation plus one.

This is an atomic-replacement strategy for the file being written. The reference prototype fsyncs the containing directory after replacement on POSIX and serializes cooperating SaveStore processes through one persistent advisory lock file. Windows retains file fsync plus atomic replacement because the standard library exposes no portable directory-fsync operation there. These mechanisms do not establish platform-independent power-loss durability or qualify network filesystems.

## 6. Loading and recovery / Caricamento e recupero

Load order:
1. Validate and load the primary file.
2. If the primary is missing or fails envelope, checksum, world-schema or reference validation, try the backup.
3. If both are invalid, raise `SaveIntegrityError`.
4. If neither primary nor backup exists, raise `FileNotFoundError`.

`SaveStore.last_recovery` reports `primary` or `backup` for the most recent successful load. Loading from backup returns the recovered in-memory world; it does not automatically rewrite or repair the primary file.

## 7. Slot listing, deletion and autosave / Elenco, eliminazione e autosave

- `list_slots()` lists both primary-backed and backup-only slots with slot ID, generation, timestamp, status and backup availability. A valid primary is `valid`; a missing primary with a valid backup is `backup_recoverable`; a damaged primary with a valid backup is `recoverable_from_backup`; slots with no valid copy are `corrupt`. Case-only filename collisions are reported as `case_conflict`; Windows-reserved names are omitted. Primary and fallback backup envelopes are validated before their status is reported.
- `delete_slot(slot_id)` removes both the primary and its backup, and reports whether either existed.
- `autosave(world, keep=3)` snapshots the existing autosave files into a fsynced recovery stage, publishes a journal under the directory lock, rotates the configured slots, writes the new `autosave-1`, then removes the journal to commit. If the process exits during rotation, the next locked SaveStore operation restores the previous complete set before reading or mutating slots.
- Retention must be an integer from 1 to 10. The default is three autosave slots.
- Autosaves are local files. No cloud synchronization or remote account is involved.
- If a process exits while the journal itself is being atomically written, its hidden `.autosave-rotation` temp file is reclaimed by the next explicit orphan-temp cleanup or save operation. Matching is deliberately exact; malformed or similarly named unrelated files are preserved.
- New autosave rotations publish journal version 2 with a SHA-256 digest for every staged original. Recovery verifies every staged file against the manifest in the complete preflight pass before changing any live target. Version-1 journals remain readable for compatibility with a journal left by an earlier application version; they retain their prior existence/type validation because they contain no staged-file digests. A positive recovery regression constructs a v1 journal, restores its original staged bytes, and verifies cleanup of journal and stage. Version-2 staged-file digests detect accidental staged-copy corruption; they are not an authentication mechanism against an actor able to rewrite both the journal and staged files.

## 8. Verification / Verifica

The save-store test module currently checks:
- round-trip equality of snapshots;
- round-trip of an owner-/operator-bound transit pass through the actual local file envelope, SHA-256 checksum validation and loaded journey planner;
- simulated failure at the final primary-file replacement, verifying that the previous primary remains valid/loadable, the backup exists, generation metadata remains correct and temporary files are cleaned up;
- rejection with `SaveIntegrityError` when both the primary and previous-generation backup are corrupted, with no invalid state returned to the caller;
- generation increments and backup creation;
- recovery from a damaged or missing primary, including explicit slot-list statuses for backup-only and corrupt-primary-but-recoverable saves;
- rejection when no valid copy exists;
- checksum mismatch detection;
- autosave rotation and bounded retention;
- exact-pattern cleanup of an abandoned hidden autosave-journal temp file, while malformed and similarly named unrelated files are preserved;
- independence of manual slots;
- path-traversal rejection;
- Windows reserved-device-name rejection, case-insensitive slot lookup/overwrite/deletion, and explicit case-collision detection in `list_slots()`;
- Windows and Linux CI coverage for slot naming, lookup, and strict save-envelope metadata validation; the test that requires two distinct filenames differing only by case runs on case-sensitive filesystems and is intentionally skipped when the target filesystem resolves both names to the same file;
- slot metadata listing and deletion.

The reference test suite runs with:

```bash
cd prototype/reference_sim
PYTHONPATH=src python -m unittest discover -s tests -v
```

## 9. Known limitations and next gates / Limiti e prossimi controlli

Not yet implemented or proven:
- engine UI for slot selection, naming, warnings and recovery choices;
- cloud saves, cross-device synchronization or encryption;
- qualification of advisory-lock behaviour on network filesystems and storage providers;
- explicit free-space reservation and graceful low-storage handling;
- systematic process-kill tests at every write boundary;
- filesystem-specific crash/power-loss qualification on Windows and Android;
- user-configurable autosave cadence and retention UI;
- migration UX and rollback policy for incompatible future formats.

**Important:** this reference implementation demonstrates tested local save mechanics. It is not evidence that the final game's save system is already integrated or production-qualified.


## 10. Directory-entry durability in the reference implementation

The reference SaveStore now calls directory fsync after successful POSIX atomic replacement. Its regression coverage verifies the file fsync plus the directory fsync call on POSIX. Windows currently retains file fsync and `os.replace`; directory-entry durability is platform-dependent and remains an explicit qualification gap. Power loss, low-storage behaviour, process interruption at every write boundary, and target-platform durability still require dedicated fault-injection tests before production claims. Existing two-process serialization coverage is a regression baseline, not a filesystem qualification.


An additional subprocess regression now terminates the writer after atomic replacement but before directory fsync. The new primary is verified loadable, and deleting it in the test confirms the previous generation remains recoverable from the backup. This checks process termination at both sides of the replacement boundary; it is not a physical power-loss test.


## 11. Cross-process writer coordination

SaveStore operations now serialize across processes through a persistent `.save-store.lock` file and native advisory locking (`fcntl.flock` on POSIX, `msvcrt.locking` on Windows). Save, autosave, load, list and delete use the same exclusive lock. The operating system releases the lock when a writer exits, including abnormal process termination; the lock file remains and is ignored by slot discovery. The regression test launches two writers that deliberately overlap while reading the same generation and verifies that the final generation advances twice and the backup is valid. Network filesystems and storage providers that do not honor these advisory-lock semantics are not qualified.


## 12. Windows advisory-lock wait semantics

The Windows writer lock now uses `msvcrt.LK_NBLCK` in a bounded-interval retry loop. Python documents that `LK_LOCK` retries only ten times at one-second intervals before raising; Microsoft documents `EACCES` as the lock-violation errno for a non-blocking attempt. The helper retries only `EACCES` at 50 ms intervals and immediately propagates unrelated errors such as an invalid descriptor. This aligns the Windows wait behavior with the blocking POSIX `flock(LOCK_EX)` path without imposing a fixed ten-second acquisition ceiling. The lock is still released in the existing `finally` block.

A deterministic regression simulates twelve consecutive contention responses followed by acquisition, then confirms a non-contention descriptor error is not swallowed. This tests the retry policy without adding a slow ten-second sleep to every Windows CI run. It does not qualify network filesystems or establish Android storage guarantees. References: [Python `msvcrt.locking`](https://docs.python.org/3/library/msvcrt.html#msvcrt.locking), [Microsoft `_locking`](https://learn.microsoft.com/en-us/cpp/c-runtime-library/reference/locking?view=msvc-170).


## 13. Interrupted autosave rotation recovery

Autosave rotation is a multi-file operation and cannot be made atomic by a sequence of individual `os.replace` calls. Before changing any autosave path, SaveStore now copies all existing `autosave-1` through `autosave-10` primary and backup files into a dedicated staging directory, fsyncs the copies, and atomically publishes a versioned recovery journal. The journal is the transaction marker. The new autosave is committed only after rotation and primary save succeed and the journal is removed.

Every public locked SaveStore operation checks for a pending journal first. Recovery restores the original file set from the preserved staging copies; it copies rather than consumes them, making recovery itself idempotent if another process termination interrupts rollback. A malformed journal, missing stage, symlink or invalid staged file fails closed instead of guessing. Orphan staging data without a journal is safe to remove because mutation starts only after journal publication. This is a cooperating-local-process recovery protocol, not a physical power-loss qualification or a network-filesystem guarantee.


The fail-closed path has negative regressions for malformed journal JSON, a missing staging directory, and a journal entry whose staged copy is absent. Each test verifies that recovery does not overwrite the affected current slot file. A journal that cannot be trusted is retained for diagnosis rather than silently discarded. These tests do not qualify physical power-loss durability or storage exhaustion.


Low-storage fault injection now covers both sides of the journal boundary. If staging fails before journal publication, no autosave path has been mutated and the next locked operation reclaims the orphan stage. If rollback cannot fsync its temporary restored copy, the journal and staged originals remain available and a later attempt can finish recovery. These tests exercise simulated ENOSPC at selected boundaries, not exhaustive disk exhaustion or physical power-loss behavior.


Recovery now performs a complete preflight pass over all journal entries and all live autosave destinations before restoring or deleting any path. This prevents a malformed/incomplete later staging entry from being discovered only after earlier generations have already been modified. A multi-entry regression supplies the first staged copy but omits the second, then verifies that neither current target is changed and the journal/stage are retained. The change improves fail-closed atomicity at the validation boundary; it does not turn the subsequent multi-file restore into a filesystem transaction.


The preflight also rejects non-regular live destination paths (for example, a directory at a reserved autosave filename) before any earlier generation is touched. A second multi-entry regression provides valid staged copies but places a directory at the later target; the first target must remain byte-for-byte unchanged and the journal/stage must remain available.


## 14. Repeatable filesystem qualification harness

`scripts/save_store_qualification.py` runs the complete SaveStore regression module on an operator-selected local filesystem. Supply an existing disposable workspace on the target volume and an explicit filesystem label. The harness refuses missing paths, non-directories and symlinks; it creates a private scratch directory there and redirects `TMPDIR`, `TEMP` and `TMP` so Python temporary files used by the tests exercise that volume. Scratch is removed unless `--keep-scratch` is requested.

Example from the repository root:

```bash
python scripts/save_store_qualification.py --workspace /mnt/disposable/save-qualification --filesystem-label ext4 --device-label linux-desktop-ssd --report qualification-results/linux-ext4.json
```

On Windows use a disposable directory on the target NTFS volume. On Android, use only a prepared app-private/test volume and an available Python environment; an emulator is not a physical-device result. The privacy-minimized JSON report records UTC times, OS/release/architecture, Python version, operator-supplied filesystem/device-class labels, unittest's observed test count and actual exit/timeout result. It omits hostnames, volume serials and absolute workspace paths.

The suite's subprocess terminations after atomic replacement and during autosave rotation/recovery are **process-crash simulations**, not power-loss tests: the operating system and storage stack remain running and may flush caches after the child exits. A passing run does not qualify physical power loss, controller write-cache behaviour, all ENOSPC states, network filesystems, Android storage providers or production game integration. Any future power-interruption experiment must use disposable media/data and a controlled, separately reported protocol; never use personal or production data.
