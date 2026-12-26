"""Atomic, checksummed save slots with backup recovery and rotating autosaves."""
from __future__ import annotations

import errno
import hashlib
import hmac
import json
import os
import re
import shutil
import tempfile
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from .kernel import World


def _acquire_windows_lock(lock_file, msvcrt) -> None:
    """Wait for Windows advisory-lock contention without a fixed retry limit.

    ``msvcrt.LK_LOCK`` gives up after ten one-second attempts. Use its
    non-blocking mode and retry only the documented lock-contention errno;
    unrelated descriptor/argument errors must still fail immediately.
    """
    while True:
        lock_file.seek(0)
        try:
            msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
            return
        except OSError as exc:
            if exc.errno != errno.EACCES:
                raise
            time.sleep(0.05)


class SaveIntegrityError(ValueError):
    """Raised when a save slot and its backup cannot be validated."""


class SaveStore:
    FORMAT_VERSION = 2
    LEGACY_FORMAT_VERSION = 1
    MAX_PRESENTATION_STATE_BYTES = 64 * 1024

    def __init__(self, root_dir: str | os.PathLike[str]):
        self.root_dir = Path(root_dir)
        self.root_dir.mkdir(parents=True, exist_ok=True)
        self.last_recovery: str | None = None

    @contextmanager
    def _writer_lock(self):
        """Serialize SaveStore operations across processes on the same directory.

        The lock file is persistent by design: the OS releases its advisory lock
        when a process exits, so a crashed writer cannot leave a stale lock held.
        """
        lock_path = self.root_dir / ".save-store.lock"
        with lock_path.open("a+b") as lock_file:
            if os.name == "nt":
                import msvcrt

                lock_file.seek(0, os.SEEK_END)
                if lock_file.tell() == 0:
                    lock_file.write(b"\\0")
                    lock_file.flush()
                _acquire_windows_lock(lock_file, msvcrt)
                try:
                    yield
                finally:
                    lock_file.seek(0)
                    msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl

                fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
                try:
                    yield
                finally:
                    fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)

    @staticmethod
    def _validate_slot_id(slot_id: str) -> str:
        if not isinstance(slot_id, str) or re.fullmatch(r"[A-Za-z0-9_-]{1,48}", slot_id) is None:
            raise ValueError("slot ID must contain 1-48 letters, digits, underscores or hyphens")
        reserved = {"CON", "PRN", "AUX", "NUL"}
        reserved.update(f"COM{index}" for index in range(1, 10))
        reserved.update(f"LPT{index}" for index in range(1, 10))
        if slot_id.upper() in reserved:
            raise ValueError("slot ID is reserved by Windows and cannot be used portably")
        return slot_id

    def _paths(self, slot_id: str) -> tuple[Path, Path]:
        slot_id = self._validate_slot_id(slot_id)
        existing_names = set()
        for path in self.root_dir.iterdir():
            if path.name.endswith(".json.bak"):
                existing = path.name[:-len(".json.bak")]
            elif path.name.endswith(".json"):
                existing = path.name[:-len(".json")]
            else:
                continue
            if re.fullmatch(r"[A-Za-z0-9_-]{1,48}", existing):
                existing_names.add(existing)
        matches = [name for name in existing_names if name.casefold() == slot_id.casefold()]
        if len(matches) > 1:
            raise ValueError("slot ID collides with existing case-insensitive slot names")
        if matches:
            slot_id = matches[0]
        primary = self.root_dir / f"{slot_id}.json"
        return primary, self.root_dir / f"{slot_id}.json.bak"

    @staticmethod
    def _canonical_world(world_data: dict) -> str:
        return json.dumps(world_data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)

    @classmethod
    def _legacy_checksum(cls, world_data: dict) -> str:
        """Checksum used by format-version-one envelopes."""
        return hashlib.sha256(cls._canonical_world(world_data).encode("utf-8")).hexdigest()

    @classmethod
    def _checksum(cls, world_data: dict, presentation_state: dict | None = None) -> str:
        """Checksum the simulation world and engine presentation as one save record."""
        payload = {
            "world": world_data,
            "presentation_state": {} if presentation_state is None else presentation_state,
        }
        return hashlib.sha256(cls._canonical_world(payload).encode("utf-8")).hexdigest()

    @classmethod
    def _validate_presentation_state(cls, value: dict | None) -> dict:
        if value is None:
            return {}
        if not isinstance(value, dict) or any(not isinstance(key, str) for key in value):
            raise ValueError("presentation state must be a JSON object")
        try:
            encoded = json.dumps(
                value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
            )
        except (TypeError, ValueError, RecursionError) as exc:
            raise ValueError("presentation state must contain finite JSON-compatible values") from exc
        if len(encoded.encode("utf-8")) > cls.MAX_PRESENTATION_STATE_BYTES:
            raise ValueError("presentation state exceeds the 65536-byte limit")
        return json.loads(encoded)

    @classmethod
    def _read_envelope(cls, path: Path) -> tuple[dict, World]:
        try:
            envelope = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise SaveIntegrityError(f"cannot read save file {path.name}") from exc
        if not isinstance(envelope, dict):
            raise SaveIntegrityError("unsupported save envelope")
        format_version = envelope.get("format_version")
        if (
            not isinstance(format_version, int)
            or isinstance(format_version, bool)
            or format_version not in (cls.LEGACY_FORMAT_VERSION, cls.FORMAT_VERSION)
        ):
            raise SaveIntegrityError("unsupported save envelope")
        generation = envelope.get("generation")
        if not isinstance(generation, int) or isinstance(generation, bool) or generation < 1:
            raise SaveIntegrityError("invalid save generation")
        saved_at = envelope.get("saved_at")
        if not isinstance(saved_at, str) or not saved_at:
            raise SaveIntegrityError("invalid save timestamp")
        try:
            saved_at_value = datetime.fromisoformat(saved_at)
        except ValueError as exc:
            raise SaveIntegrityError("invalid save timestamp") from exc
        if saved_at_value.tzinfo is None or saved_at_value.utcoffset() != timezone.utc.utcoffset(saved_at_value):
            raise SaveIntegrityError("save timestamp must be timezone-aware UTC")
        world_data = envelope.get("world")
        checksum = envelope.get("checksum")
        if not isinstance(world_data, dict) or not isinstance(checksum, str):
            raise SaveIntegrityError("save envelope is incomplete")
        if format_version == cls.LEGACY_FORMAT_VERSION:
            # Legacy slots protected only the kernel snapshot. Keep them readable
            # while new writes move both authorities into one format-v2 envelope.
            expected = cls._legacy_checksum(world_data)
        else:
            if "presentation_state" not in envelope:
                raise SaveIntegrityError("save envelope is missing presentation state")
            try:
                presentation_state = cls._validate_presentation_state(envelope["presentation_state"])
            except ValueError as exc:
                raise SaveIntegrityError("presentation state failed validation") from exc
            expected = cls._checksum(world_data, presentation_state)
        if not hmac.compare_digest(checksum, expected):
            raise SaveIntegrityError("save checksum mismatch")
        try:
            world = World.from_json(cls._canonical_world(world_data))
        except Exception as exc:
            raise SaveIntegrityError("saved world data failed validation") from exc
        return envelope, world

    def _atomic_write(self, target: Path, content: str) -> None:
        fd, temp_name = tempfile.mkstemp(prefix=f".{target.stem}.", suffix=".tmp", dir=self.root_dir)
        temp_path = Path(temp_name)
        try:
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(content)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_path, target)
            self._fsync_directory()
        finally:
            try:
                temp_path.unlink(missing_ok=True)
            except OSError:
                pass

    def _fsync_directory(self) -> None:
        """Persist directory-entry changes on POSIX after an atomic replacement.

        The standard library does not expose a portable directory-fsync operation
        on Windows, so that platform retains file fsync plus os.replace semantics.
        """
        if os.name != "posix":
            return
        flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
        descriptor = os.open(self.root_dir, flags)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)

    def _cleanup_orphaned_temps_unlocked(self) -> int:
        """Remove only SaveStore temp files after acquiring the directory lock.

        Every cooperating writer creates these files while holding the same
        advisory lock. Therefore, a matching file cannot belong to a live
        SaveStore operation while this method owns the lock. The patterns are
        deliberately narrow so unrelated application temp files are untouched.
        """
        patterns = (
            re.compile(r"^\.[A-Za-z0-9_-]{1,48}\.[A-Za-z0-9_-]{8}\.tmp$"),
            re.compile(r"^\.\.autosave-rotation\.[A-Za-z0-9_-]{8}\.tmp$"),
            re.compile(r"^[A-Za-z0-9_-]{1,48}\.json\.bak\.tmp$"),
        )
        removed = 0
        for candidate in self.root_dir.iterdir():
            if candidate.is_symlink() or not candidate.is_file():
                continue
            if not any(pattern.fullmatch(candidate.name) for pattern in patterns):
                continue
            try:
                candidate.unlink()
                removed += 1
            except FileNotFoundError:
                # A non-cooperating external process may have removed it.
                continue
        return removed

    def cleanup_orphaned_temps(self) -> int:
        """Reclaim abandoned SaveStore temp files under the cross-process lock.

        This is safe for cooperating local SaveStore processes. Network
        filesystems and external writers that ignore the advisory lock are not
        covered by this guarantee.
        """
        with self._writer_lock():
            self._recover_autosave_rotation_unlocked()
            return self._cleanup_orphaned_temps_unlocked()

    def save_slot(
        self, slot_id: str, world: World, presentation_state: dict | None = None
    ) -> dict:
        with self._writer_lock():
            self._recover_autosave_rotation_unlocked()
            return self._save_slot_unlocked(slot_id, world, presentation_state)

    def _save_slot_unlocked(
        self, slot_id: str, world: World, presentation_state: dict | None = None
    ) -> dict:
        presentation_state = self._validate_presentation_state(presentation_state)
        self._cleanup_orphaned_temps_unlocked()
        primary, backup = self._paths(slot_id)
        valid_generations = []
        primary_valid = False
        if primary.exists():
            try:
                old_envelope, _ = self._read_envelope(primary)
                valid_generations.append(old_envelope["generation"])
                primary_valid = True
            except SaveIntegrityError:
                pass
        if backup.exists():
            try:
                backup_envelope, _ = self._read_envelope(backup)
                valid_generations.append(backup_envelope["generation"])
            except SaveIntegrityError:
                pass
        generation = max(valid_generations, default=0) + 1
        if primary_valid:
            backup_temp = backup.with_name(backup.name + ".tmp")
            try:
                shutil.copy2(primary, backup_temp)
                os.replace(backup_temp, backup)
            finally:
                backup_temp.unlink(missing_ok=True)
        world_data = world.snapshot()
        envelope = {
            "format_version": self.FORMAT_VERSION,
            "generation": generation,
            "saved_at": datetime.now(timezone.utc).isoformat(),
            "checksum": self._checksum(world_data, presentation_state),
            "world": world_data,
            "presentation_state": presentation_state,
        }
        self._atomic_write(primary, json.dumps(envelope, ensure_ascii=False, sort_keys=True, indent=2))
        self.last_recovery = None
        return {"slot_id": primary.stem, "generation": generation, "checksum": envelope["checksum"]}

    def load_slot(self, slot_id: str) -> World:
        """Load the simulation snapshot; use load_slot_record for presentation too."""
        world, _ = self.load_slot_record(slot_id)
        return world

    def load_slot_record(self, slot_id: str) -> tuple[World, dict]:
        """Load one atomic simulation/presentation record with backup recovery."""
        with self._writer_lock():
            self._recover_autosave_rotation_unlocked()
            return self._load_slot_record_unlocked(slot_id)

    def _load_slot_unlocked(self, slot_id: str) -> World:
        return self._load_slot_record_unlocked(slot_id)[0]

    def _load_slot_record_unlocked(self, slot_id: str) -> tuple[World, dict]:
        primary, backup = self._paths(slot_id)
        primary_error: Exception | None = None
        if primary.exists():
            try:
                envelope, world = self._read_envelope(primary)
                self.last_recovery = "primary"
                return world, envelope.get("presentation_state", {})
            except SaveIntegrityError as exc:
                primary_error = exc
        if backup.exists():
            try:
                envelope, world = self._read_envelope(backup)
                self.last_recovery = "backup"
                return world, envelope.get("presentation_state", {})
            except SaveIntegrityError as backup_error:
                raise SaveIntegrityError(f"primary and backup are invalid for slot {slot_id}") from backup_error
        if primary_error:
            raise SaveIntegrityError(f"save slot {slot_id} is corrupt and has no valid backup") from primary_error
        raise FileNotFoundError(f"save slot not found: {slot_id}")

    def list_slots(self) -> list[dict]:
        with self._writer_lock():
            self._recover_autosave_rotation_unlocked()
            return self._list_slots_unlocked()

    def _list_slots_unlocked(self) -> list[dict]:
        slots = []
        names_by_casefold: dict[str, set[str]] = {}
        primary_names: set[str] = set()
        backup_names: set[str] = set()

        for candidate in self.root_dir.iterdir():
            if candidate.name.endswith(".json.bak"):
                existing = candidate.name[:-len(".json.bak")]
                backup_names.add(existing)
            elif candidate.name.endswith(".json"):
                existing = candidate.name[:-len(".json")]
                primary_names.add(existing)
            else:
                continue
            if re.fullmatch(r"[A-Za-z0-9_-]{1,48}", existing):
                names_by_casefold.setdefault(existing.casefold(), set()).add(existing)

        # Include backup-only slots: a previous generation may be the only
        # surviving save after an interrupted or externally damaged write.
        slot_names = sorted(primary_names | backup_names, key=lambda value: (value.casefold(), value))
        for slot_id in slot_names:
            if re.fullmatch(r"[A-Za-z0-9_-]{1,48}", slot_id) is None:
                continue
            try:
                self._validate_slot_id(slot_id)
            except ValueError:
                continue

            primary = self.root_dir / f"{slot_id}.json"
            backup = self.root_dir / f"{slot_id}.json.bak"
            has_backup = backup.exists()
            collisions = names_by_casefold.get(slot_id.casefold(), {slot_id})
            if len(collisions) > 1:
                slots.append({
                    "slot_id": slot_id,
                    "generation": None,
                    "saved_at": None,
                    "status": "case_conflict",
                    "has_backup": has_backup,
                })
                continue

            if primary.exists():
                try:
                    envelope, _ = self._read_envelope(primary)
                    slots.append({
                        "slot_id": slot_id,
                        "generation": envelope["generation"],
                        "saved_at": envelope.get("saved_at"),
                        "status": "valid",
                        "has_backup": has_backup,
                    })
                    continue
                except SaveIntegrityError:
                    pass

                if backup.exists():
                    try:
                        envelope, _ = self._read_envelope(backup)
                        slots.append({
                            "slot_id": slot_id,
                            "generation": envelope["generation"],
                            "saved_at": envelope.get("saved_at"),
                            "status": "recoverable_from_backup",
                            "has_backup": True,
                        })
                        continue
                    except SaveIntegrityError:
                        pass
                slots.append({
                    "slot_id": slot_id,
                    "generation": None,
                    "saved_at": None,
                    "status": "corrupt",
                    "has_backup": has_backup,
                })
                continue

            if backup.exists():
                try:
                    envelope, _ = self._read_envelope(backup)
                    slots.append({
                        "slot_id": slot_id,
                        "generation": envelope["generation"],
                        "saved_at": envelope.get("saved_at"),
                        "status": "backup_recoverable",
                        "has_backup": True,
                    })
                except SaveIntegrityError:
                    slots.append({
                        "slot_id": slot_id,
                        "generation": None,
                        "saved_at": None,
                        "status": "corrupt",
                        "has_backup": True,
                    })
        return slots

    def delete_slot(self, slot_id: str) -> bool:
        with self._writer_lock():
            self._recover_autosave_rotation_unlocked()
            primary, backup = self._paths(slot_id)
            existed = primary.exists() or backup.exists()
            primary.unlink(missing_ok=True)
            backup.unlink(missing_ok=True)
            return existed

    def _fsync_directory_path(self, directory: Path) -> None:
        if os.name != "posix":
            return
        flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
        descriptor = os.open(directory, flags)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)

    def _autosave_rotation_paths(self) -> tuple[Path, Path]:
        return (
            self.root_dir / ".autosave-rotation.json",
            self.root_dir / ".autosave-rotation-stage",
        )

    @staticmethod
    def _file_sha256(path: Path) -> str:
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()

    def _recover_autosave_rotation_unlocked(self) -> None:
        """Roll back an interrupted multi-file autosave rotation, idempotently.

        A durable journal is published only after every previous autosave file
        has been copied and fsynced into the staging directory. Recovery copies
        those originals back (never consumes the staged copies), so recovery
        itself can be interrupted and safely retried by the next locked caller.
        """
        journal, stage = self._autosave_rotation_paths()
        if not journal.exists():
            if journal.is_symlink():
                raise SaveIntegrityError("autosave rotation journal must not be a symlink")
            if stage.is_symlink():
                raise SaveIntegrityError("autosave rotation staging path must not be a symlink")
            if stage.exists():
                # Persist the journal's absence before discarding the only
                # rollback copies. If directory fsync fails, retain the stage.
                self._fsync_directory()
                shutil.rmtree(stage)
                self._fsync_directory()
            return
        if journal.is_symlink() or not journal.is_file():
            raise SaveIntegrityError("autosave rotation journal is not a regular file")
        if stage.is_symlink() or not stage.is_dir():
            raise SaveIntegrityError("autosave rotation staging data is missing or invalid")
        try:
            manifest = json.loads(journal.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise SaveIntegrityError("autosave rotation journal cannot be read") from exc
        version = manifest.get("version") if isinstance(manifest, dict) else None
        if not isinstance(version, int) or isinstance(version, bool) or version not in (1, 2):
            raise SaveIntegrityError("unsupported autosave rotation journal")
        filenames = manifest.get("files")
        allowed = {
            f"autosave-{index}.json{suffix}"
            for index in range(1, 11)
            for suffix in ("", ".bak")
        }
        if (not isinstance(filenames, list)
                or any(not isinstance(name, str) or name not in allowed for name in filenames)
                or len(filenames) != len(set(filenames))):
            raise SaveIntegrityError("autosave rotation journal contains invalid filenames")
        saved = set(filenames)
        checksums = manifest.get("checksums")
        if version == 1:
            # Backward compatibility: a v1 journal predates staged-file digests.
            # Continue to recover it using the original existence/type checks.
            if "checksums" in manifest:
                raise SaveIntegrityError("autosave rotation journal has unexpected checksums")
            checksums = None
        else:
            if (not isinstance(checksums, dict) or set(checksums) != saved
                    or any(not isinstance(value, str)
                           or re.fullmatch(r"[0-9a-f]{64}", value) is None
                           for value in checksums.values())):
                raise SaveIntegrityError("autosave rotation journal contains invalid checksums")
        # Validate the entire recovery set before mutating any live autosave.
        # Otherwise a missing later staged copy could be discovered only after
        # earlier generations had already been restored or deleted.
        for index in range(1, 11):
            for suffix in ("", ".bak"):
                name = f"autosave-{index}.json{suffix}"
                target = self.root_dir / name
                if target.exists() and not target.is_file() and not target.is_symlink():
                    raise SaveIntegrityError(f"autosave path is not a regular file: {name}")
                if name in saved:
                    source = stage / name
                    if source.is_symlink() or not source.is_file():
                        raise SaveIntegrityError(f"autosave recovery copy is missing: {name}")
                    if checksums is not None:
                        try:
                            actual_checksum = self._file_sha256(source)
                        except OSError as exc:
                            raise SaveIntegrityError(
                                f"autosave recovery copy cannot be read: {name}"
                            ) from exc
                        if not hmac.compare_digest(actual_checksum, checksums[name]):
                            raise SaveIntegrityError(
                                f"autosave recovery copy checksum mismatch: {name}"
                            )

        for index in range(1, 11):
            for suffix in ("", ".bak"):
                name = f"autosave-{index}.json{suffix}"
                target = self.root_dir / name
                if name not in saved:
                    target.unlink(missing_ok=True)
                    continue
                source = stage / name
                descriptor, temp_name = tempfile.mkstemp(
                    prefix=f".autosave-{index}.", suffix=".tmp", dir=self.root_dir
                )
                temp_path = Path(temp_name)
                try:
                    with os.fdopen(descriptor, "wb") as destination, source.open("rb") as original:
                        shutil.copyfileobj(original, destination)
                        destination.flush()
                        os.fsync(destination.fileno())
                    os.replace(temp_path, target)
                    self._fsync_directory()
                finally:
                    temp_path.unlink(missing_ok=True)
        self._fsync_directory()
        journal.unlink()
        self._fsync_directory()
        shutil.rmtree(stage)
        self._fsync_directory()

    def _begin_autosave_rotation_unlocked(self) -> None:
        journal, stage = self._autosave_rotation_paths()
        if journal.exists() or stage.exists():
            self._recover_autosave_rotation_unlocked()
        stage.mkdir()
        filenames = []
        checksums = {}
        for index in range(1, 11):
            for suffix in ("", ".bak"):
                name = f"autosave-{index}.json{suffix}"
                source = self.root_dir / name
                if not source.exists() and not source.is_symlink():
                    continue
                if source.is_symlink() or not source.is_file():
                    raise SaveIntegrityError(f"autosave path is not a regular file: {name}")
                destination = stage / name
                shutil.copy2(source, destination)
                with destination.open("rb+") as handle:
                    os.fsync(handle.fileno())
                filenames.append(name)
                checksums[name] = self._file_sha256(destination)
        self._fsync_directory_path(stage)
        self._fsync_directory()
        self._atomic_write(journal, json.dumps(
            {"version": 2, "files": sorted(filenames), "checksums": checksums},
            sort_keys=True, separators=(",", ":")
        ))

    def _finish_autosave_rotation_unlocked(self) -> None:
        journal, stage = self._autosave_rotation_paths()
        journal.unlink()
        self._fsync_directory()
        shutil.rmtree(stage)
        self._fsync_directory()

    def autosave(self, world: World, keep: int = 3) -> dict:
        with self._writer_lock():
            self._recover_autosave_rotation_unlocked()
            if not isinstance(keep, int) or isinstance(keep, bool) or not 1 <= keep <= 10:
                raise ValueError("autosave retention must be between 1 and 10")
            self._begin_autosave_rotation_unlocked()
            try:
                for index in range(keep, 1, -1):
                    source, source_backup = self._paths(f"autosave-{index - 1}")
                    target, target_backup = self._paths(f"autosave-{index}")
                    target.unlink(missing_ok=True)
                    target_backup.unlink(missing_ok=True)
                    if source.exists():
                        os.replace(source, target)
                    if source_backup.exists():
                        os.replace(source_backup, target_backup)
                if keep == 1:
                    _, backup = self._paths("autosave-1")
                    backup.unlink(missing_ok=True)
                result = self._save_slot_unlocked("autosave-1", world)
                self._finish_autosave_rotation_unlocked()
                return result
            except BaseException:
                # Restore the previous complete rotation before surfacing an
                # ordinary failure. A process kill leaves the durable journal
                # for the next operation to recover under the same lock.
                self._recover_autosave_rotation_unlocked()
                raise
