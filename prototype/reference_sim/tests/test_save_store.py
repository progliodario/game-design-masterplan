import errno
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from lifesim import World, SaveStore, SaveIntegrityError, Person, RouteNode, TransitLine
from lifesim.save_store import _acquire_windows_lock


def make_world():
    return World(datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc))


class SaveStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = SaveStore(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_save_and_load_round_trip(self):
        world = make_world()
        with patch("lifesim.save_store.os.fsync", wraps=os.fsync) as sync_file:
            result = self.store.save_slot("manual-1", world)
        # POSIX persists both file contents and the replaced directory entry;
        # Windows currently exposes only the file fsync through the stdlib.
        self.assertEqual(sync_file.call_count, 2 if os.name == "posix" else 1)
        restored = self.store.load_slot("manual-1")
        self.assertEqual(restored.snapshot(), world.snapshot())
        self.assertEqual(result["generation"], 1)
        self.assertEqual(self.store.last_recovery, "primary")

    def test_transit_pass_survives_atomic_file_save_and_load(self):
        world = make_world()
        person = Person("npc-1", "Ada", money_cents=1000)
        person.location_id = "stop-a"
        world.add_person(person)
        world.add_route_node(RouteNode("stop-a", "Stop A"))
        world.add_route_node(RouteNode("stop-b", "Stop B"))
        world.add_transit_line(TransitLine(
            "line-1", "City Bus", "bus", ["stop-a", "stop-b"], [5],
            15, 8 * 60, 9 * 60, [3], 200, "treasury"
        ))
        world.buy_transit_pass("npc-1", "saved-bus-pass", 60, ["bus"], 300, "treasury")

        self.store.save_slot("transit-pass", world)
        restored = self.store.load_slot("transit-pass")

        self.assertEqual(restored.transit_passes["saved-bus-pass"],
                         world.transit_passes["saved-bus-pass"])
        plan = restored.plan_transit_journey("npc-1", "stop-b")
        self.assertEqual(plan["fare_cents"], 0)
        self.assertEqual(plan["pass_ids"], ["saved-bus-pass"])

    def test_overwrite_increments_generation_and_creates_backup(self):
        world = make_world()
        self.store.save_slot("manual-1", world)
        world.advance(5)
        result = self.store.save_slot("manual-1", world)
        self.assertEqual(result["generation"], 2)
        self.assertTrue(Path(self.temp.name, "manual-1.json.bak").exists())
        self.assertEqual(self.store.load_slot("manual-1").clock, world.clock)

    def test_failed_atomic_primary_replace_preserves_previous_save(self):
        world = make_world()
        original_clock = world.clock
        self.store.save_slot("manual-1", world)
        world.advance(5)

        real_replace = os.replace

        def fail_primary_replace(source, target):
            if Path(target).name == "manual-1.json":
                raise OSError("simulated failure before atomic primary replacement")
            return real_replace(source, target)

        with patch("lifesim.save_store.os.replace", side_effect=fail_primary_replace):
            with self.assertRaises(OSError):
                self.store.save_slot("manual-1", world)

        # The old primary remains complete and loadable after the failed replace.
        restored = self.store.load_slot("manual-1")
        self.assertEqual(restored.clock, original_clock)
        self.assertEqual(self.store.last_recovery, "primary")
        slots = self.store.list_slots()
        self.assertEqual(len(slots), 1)
        self.assertEqual(slots[0]["generation"], 1)
        self.assertEqual(slots[0]["status"], "valid")
        self.assertTrue(Path(self.temp.name, "manual-1.json.bak").exists())
        self.assertFalse(any(path.suffix == ".tmp" for path in Path(self.temp.name).iterdir()))

    def test_disk_full_during_temp_file_fsync_preserves_previous_save(self):
        world = make_world()
        original_clock = world.clock
        self.store.save_slot("manual-1", world)
        world.advance(5)

        with patch("lifesim.save_store.os.fsync",
                   side_effect=OSError(errno.ENOSPC, "simulated disk full")):
            with self.assertRaises(OSError) as raised:
                self.store.save_slot("manual-1", world)

        self.assertEqual(raised.exception.errno, errno.ENOSPC)
        self.assertEqual(self.store.load_slot("manual-1").clock, original_clock)
        self.assertEqual(self.store.list_slots()[0]["generation"], 1)
        self.assertFalse(any(path.suffix == ".tmp" for path in Path(self.temp.name).iterdir()))

    def test_abrupt_process_exit_before_replace_keeps_previous_save_loadable(self):
        world = make_world()
        original_clock = world.clock
        self.store.save_slot("manual-1", world)
        script = """
import os
import sys
from datetime import datetime, timezone
from lifesim import SaveStore, World
import lifesim.save_store as save_store_module

real_fsync = os.fsync
def exit_after_file_fsync(fd):
    real_fsync(fd)
    os._exit(73)

save_store_module.os.fsync = exit_after_file_fsync
store = SaveStore(sys.argv[1])
world = World(datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc))
world.advance(5)
store.save_slot("manual-1", world)
"""
        env = os.environ.copy()
        source_dir = str(Path(__file__).resolve().parents[1] / "src")
        env["PYTHONPATH"] = source_dir + os.pathsep + env.get("PYTHONPATH", "")
        result = subprocess.run(
            [sys.executable, "-c", script, self.temp.name],
            cwd=Path(__file__).resolve().parents[1],
            env=env,
            check=False,
            timeout=30,
        )

        self.assertEqual(result.returncode, 73)
        self.assertEqual(self.store.load_slot("manual-1").clock, original_clock)
        self.assertEqual(self.store.list_slots()[0]["status"], "valid")
        # A killed writer can leave an orphan temporary file. Read-only load/list
        # operations leave it untouched; the next save reclaims it while holding
        # the shared cross-process lock.
        self.assertTrue(any(path.suffix == ".tmp" for path in Path(self.temp.name).iterdir()))

    def test_cleanup_orphaned_temps_removes_only_save_store_patterns(self):
        root = Path(self.temp.name)
        abandoned_primary = root / ".manual-1.abcdefgh.tmp"
        abandoned_backup = root / "manual-1.json.bak.tmp"
        unrelated_temp = root / "unrelated.tmp"
        malformed_temp = root / ".manual-1.short.tmp"
        for path in (abandoned_primary, abandoned_backup, unrelated_temp, malformed_temp):
            path.write_text("orphan", encoding="utf-8")

        removed = self.store.cleanup_orphaned_temps()

        self.assertEqual(removed, 2)
        self.assertFalse(abandoned_primary.exists())
        self.assertFalse(abandoned_backup.exists())
        self.assertTrue(unrelated_temp.exists())
        self.assertTrue(malformed_temp.exists())
        self.assertEqual(self.store.cleanup_orphaned_temps(), 0)

    def test_cleanup_reclaims_interrupted_autosave_journal_temp_only(self):
        root = Path(self.temp.name)
        abandoned_journal_temp = root / "..autosave-rotation.abcdefgh.tmp"
        unrelated_hidden_temp = root / "..autosave-rotation.short.tmp"
        similarly_named_temp = root / "..autosave-rotationx.abcdefgh.tmp"
        for path in (abandoned_journal_temp, unrelated_hidden_temp, similarly_named_temp):
            path.write_text("orphan", encoding="utf-8")

        removed = self.store.cleanup_orphaned_temps()

        self.assertEqual(removed, 1)
        self.assertFalse(abandoned_journal_temp.exists())
        self.assertTrue(unrelated_hidden_temp.exists())
        self.assertTrue(similarly_named_temp.exists())
        self.assertEqual(self.store.cleanup_orphaned_temps(), 0)

    def test_save_automatically_reclaims_abandoned_temp_files_under_lock(self):
        root = Path(self.temp.name)
        abandoned_primary = root / ".manual-1.abcdefgh.tmp"
        abandoned_backup = root / "manual-1.json.bak.tmp"
        abandoned_primary.write_text("interrupted primary write", encoding="utf-8")
        abandoned_backup.write_text("interrupted backup copy", encoding="utf-8")

        result = self.store.save_slot("manual-1", make_world())

        self.assertEqual(result["generation"], 1)
        self.assertFalse(abandoned_primary.exists())
        self.assertFalse(abandoned_backup.exists())
        self.assertEqual(self.store.load_slot("manual-1").clock, make_world().clock)

    def test_concurrent_process_writers_serialize_slot_generations(self):
        self.store.save_slot("manual-1", make_world())
        script = """
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from lifesim import SaveStore, World

original_read = SaveStore._read_envelope
def delayed_read(path):
    result = original_read(path)
    if Path(path).name == "manual-1.json":
        time.sleep(0.3)
    return result

SaveStore._read_envelope = staticmethod(delayed_read)
store = SaveStore(sys.argv[1])
world = World(datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc))
world.advance(int(sys.argv[2]))
store.save_slot("manual-1", world)
"""
        env = os.environ.copy()
        source_dir = str(Path(__file__).resolve().parents[1] / "src")
        env["PYTHONPATH"] = source_dir + os.pathsep + env.get("PYTHONPATH", "")
        cwd = Path(__file__).resolve().parents[1]
        writers = [
            subprocess.Popen(
                [sys.executable, "-c", script, self.temp.name, str(minutes)],
                cwd=cwd,
                env=env,
            )
            for minutes in (5, 10)
        ]
        return_codes = [writer.wait(timeout=30) for writer in writers]

        self.assertEqual(return_codes, [0, 0])
        slots = self.store.list_slots()
        self.assertEqual(len(slots), 1)
        self.assertEqual(slots[0]["generation"], 3)
        self.assertTrue(slots[0]["has_backup"])
        backup_envelope, _ = SaveStore._read_envelope(
            Path(self.temp.name, "manual-1.json.bak")
        )
        self.assertEqual(backup_envelope["generation"], 2)

        # Windows LK_LOCK stops after ten one-second attempts. Exercise the
        # production retry helper beyond that boundary without a slow test.
        attempts = 0

        def contend_then_acquire(fd, mode, byte_count):
            nonlocal attempts
            self.assertEqual(mode, 1)
            self.assertEqual(byte_count, 1)
            attempts += 1
            if attempts <= 12:
                raise OSError(errno.EACCES, "simulated lock contention")

        lock_path = Path(self.temp.name, "retry-lock.fixture")
        fake_msvcrt = SimpleNamespace(LK_NBLCK=1, locking=contend_then_acquire)
        with lock_path.open("a+b") as lock_file:
            with patch("lifesim.save_store.time.sleep") as sleep:
                _acquire_windows_lock(lock_file, fake_msvcrt)
        self.assertEqual(attempts, 13)
        self.assertEqual(sleep.call_count, 12)

        def invalid_descriptor(fd, mode, byte_count):
            raise OSError(errno.EBADF, "simulated invalid descriptor")

        with lock_path.open("a+b") as lock_file:
            with self.assertRaises(OSError) as raised:
                _acquire_windows_lock(
                    lock_file, SimpleNamespace(LK_NBLCK=1, locking=invalid_descriptor)
                )
        self.assertEqual(raised.exception.errno, errno.EBADF)

    def test_cross_process_delete_waits_for_atomic_writer(self):
        """A delete must not race the writer's temp-file/replace window."""
        self.store.save_slot("manual-1", make_world())
        root = Path(self.temp.name)
        writer_entered_atomic_write = root / "writer-entered-atomic-write"
        deleter_started = root / "deleter-started"

        writer_script = """
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from lifesim import SaveStore, World

original_atomic_write = SaveStore._atomic_write
def delayed_atomic_write(self, target, content):
    Path(sys.argv[2]).write_text("entered", encoding="utf-8")
    time.sleep(1.0)
    return original_atomic_write(self, target, content)

SaveStore._atomic_write = delayed_atomic_write
store = SaveStore(sys.argv[1])
world = World(datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc))
world.advance(5)
store.save_slot("manual-1", world)
"""
        deleter_script = """
import sys
from pathlib import Path
from lifesim import SaveStore

Path(sys.argv[2]).write_text("started", encoding="utf-8")
SaveStore(sys.argv[1]).delete_slot("manual-1")
"""
        env = os.environ.copy()
        source_dir = str(Path(__file__).resolve().parents[1] / "src")
        env["PYTHONPATH"] = source_dir + os.pathsep + env.get("PYTHONPATH", "")
        cwd = Path(__file__).resolve().parents[1]

        writer = subprocess.Popen(
            [sys.executable, "-c", writer_script, self.temp.name, str(writer_entered_atomic_write)],
            cwd=cwd,
            env=env,
        )
        deadline = time.monotonic() + 10
        while not writer_entered_atomic_write.exists() and time.monotonic() < deadline:
            if writer.poll() is not None:
                self.fail(f"writer exited before entering atomic write: {writer.returncode}")
            time.sleep(0.01)
        self.assertTrue(writer_entered_atomic_write.exists(), "writer did not acquire the store lock")

        deleter = subprocess.Popen(
            [sys.executable, "-c", deleter_script, self.temp.name, str(deleter_started)],
            cwd=cwd,
            env=env,
        )
        try:
            deadline = time.monotonic() + 10
            while not deleter_started.exists() and time.monotonic() < deadline:
                if deleter.poll() is not None:
                    self.fail(f"deleter exited before signalling start: {deleter.returncode}")
                time.sleep(0.01)
            self.assertTrue(deleter_started.exists(), "deleter did not start")
            self.assertEqual(writer.wait(timeout=30), 0)
            self.assertEqual(deleter.wait(timeout=30), 0)
        finally:
            if writer.poll() is None:
                writer.kill()
                writer.wait(timeout=10)
            if deleter.poll() is None:
                deleter.kill()
                deleter.wait(timeout=10)

        # The delete operation must serialize after the writer's atomic replace;
        # it may not race the temp-file/replace window and leave a resurrected slot.
        self.assertEqual(self.store.list_slots(), [])
        self.assertFalse((root / "manual-1.json").exists())
        self.assertFalse((root / "manual-1.json.bak").exists())

    def test_abrupt_process_exit_after_replace_keeps_new_save_and_previous_backup(self):
        original_world = make_world()
        original_clock = original_world.clock
        self.store.save_slot("manual-1", original_world)
        script = """
import os
import sys
from datetime import datetime, timezone
from lifesim import SaveStore, World

store = SaveStore(sys.argv[1])
def exit_after_replace():
    os._exit(74)

store._fsync_directory = exit_after_replace
world = World(datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc))
world.advance(5)
store.save_slot("manual-1", world)
"""
        env = os.environ.copy()
        source_dir = str(Path(__file__).resolve().parents[1] / "src")
        env["PYTHONPATH"] = source_dir + os.pathsep + env.get("PYTHONPATH", "")
        result = subprocess.run(
            [sys.executable, "-c", script, self.temp.name],
            cwd=Path(__file__).resolve().parents[1],
            env=env,
            check=False,
            timeout=30,
        )

        self.assertEqual(result.returncode, 74)
        # Replacement completed before the process was terminated: the new
        # primary is valid, and the previous generation remains in the backup.
        self.assertEqual(self.store.load_slot("manual-1").clock, original_clock.replace(minute=5))
        self.assertEqual(self.store.list_slots()[0]["generation"], 2)
        self.assertTrue(Path(self.temp.name, "manual-1.json.bak").exists())
        Path(self.temp.name, "manual-1.json").unlink()
        self.assertEqual(self.store.load_slot("manual-1").clock, original_clock)
        self.assertEqual(self.store.last_recovery, "backup")

    def test_directory_fsync_failure_reports_uncertain_commit_after_replace(self):
        world = make_world()
        self.store.save_slot("manual-1", world)
        world.advance(5)

        with patch.object(self.store, "_fsync_directory",
                          side_effect=OSError(errno.EIO, "simulated directory fsync failure")):
            with self.assertRaises(OSError) as raised:
                self.store.save_slot("manual-1", world)

        self.assertEqual(raised.exception.errno, errno.EIO)
        # os.replace already happened: report the durability error, but do not
        # pretend the operation rolled back or discard the new valid primary.
        restored = self.store.load_slot("manual-1")
        self.assertEqual(restored.clock, world.clock)
        self.assertEqual(self.store.last_recovery, "primary")
        self.assertEqual(self.store.list_slots()[0]["generation"], 2)

    def test_corrupt_primary_recovers_previous_backup(self):
        world = make_world()
        self.store.save_slot("manual-1", world)
        world.advance(5)
        self.store.save_slot("manual-1", world)
        Path(self.temp.name, "manual-1.json").write_text("{broken", encoding="utf-8")
        restored = self.store.load_slot("manual-1")
        self.assertEqual(restored.clock, datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc))
        self.assertEqual(self.store.last_recovery, "backup")

    def test_corrupt_primary_without_backup_raises_integrity_error(self):
        self.store.save_slot("manual-1", make_world())
        Path(self.temp.name, "manual-1.json").write_text("not-json", encoding="utf-8")
        with self.assertRaises(SaveIntegrityError):
            self.store.load_slot("manual-1")

    def test_corrupt_primary_and_backup_both_raise_integrity_error(self):
        world = make_world()
        self.store.save_slot("manual-1", world)
        world.advance(5)
        self.store.save_slot("manual-1", world)

        Path(self.temp.name, "manual-1.json").write_text("{broken-primary", encoding="utf-8")
        Path(self.temp.name, "manual-1.json.bak").write_text("{broken-backup", encoding="utf-8")

        with self.assertRaisesRegex(SaveIntegrityError, "primary and backup are invalid"):
            self.store.load_slot("manual-1")

    def _rewrite_save_metadata(self, **changes):
        path = Path(self.temp.name, "metadata.json")
        envelope = json.loads(path.read_text(encoding="utf-8"))
        envelope.update(changes)
        path.write_text(json.dumps(envelope), encoding="utf-8")
        return path

    def test_save_envelope_rejects_non_integer_or_unsupported_versions(self):
        for version in (True, 1.0, "1", "2", None, 0, 3):
            with self.subTest(format_version=version):
                self.store.save_slot("metadata", make_world())
                self._rewrite_save_metadata(format_version=version)
                with self.assertRaises(SaveIntegrityError):
                    self.store.load_slot("metadata")
                self.store.delete_slot("metadata")

    def test_save_envelope_requires_valid_timezone_aware_utc_timestamp(self):
        for saved_at in (None, "", "not-a-timestamp", "2026-01-01T08:00:00",
                         "2026-01-01T08:00:00+01:00"):
            with self.subTest(saved_at=saved_at):
                self.store.save_slot("metadata", make_world())
                self._rewrite_save_metadata(saved_at=saved_at)
                with self.assertRaises(SaveIntegrityError):
                    self.store.load_slot("metadata")
                self.store.delete_slot("metadata")

    def test_save_envelope_requires_positive_integer_generation_not_boolean(self):
        for generation in (True, 1.0, 0, "1"):
            with self.subTest(generation=generation):
                self.store.save_slot("metadata", make_world())
                self._rewrite_save_metadata(generation=generation)
                with self.assertRaises(SaveIntegrityError):
                    self.store.load_slot("metadata")
                self.store.delete_slot("metadata")

    def test_checksum_detects_modified_world_data(self):
        self.store.save_slot("manual-1", make_world())
        path = Path(self.temp.name, "manual-1.json")
        envelope = json.loads(path.read_text(encoding="utf-8"))
        envelope["world"]["treasury_cents"] += 1
        path.write_text(json.dumps(envelope), encoding="utf-8")
        with self.assertRaises(SaveIntegrityError):
            self.store.load_slot("manual-1")

    def test_autosave_rotation_keeps_newest_configured_slots(self):
        world = make_world()
        self.store.autosave(world, keep=3)
        world.advance(1)
        self.store.autosave(world, keep=3)
        world.advance(1)
        self.store.autosave(world, keep=3)
        self.assertEqual(self.store.load_slot("autosave-1").clock, world.clock)
        self.assertEqual(self.store.load_slot("autosave-3").clock, datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc))
        self.assertEqual(len([x for x in self.store.list_slots() if x["slot_id"].startswith("autosave-")]), 3)

    def test_abrupt_exit_during_autosave_rotation_restores_previous_generations(self):
        world = make_world()
        for minute in (0, 1, 2):
            world.advance(1 if minute else 0)
            self.store.autosave(world, keep=3)

        before = {
            index: self.store.load_slot(f"autosave-{index}").clock
            for index in range(1, 4)
        }
        script = """
import os
import sys
from datetime import datetime, timezone
from lifesim import SaveStore, World
import lifesim.save_store as save_store_module

real_replace = os.replace
def replace_then_terminate(source, target):
    real_replace(source, target)
    if os.path.basename(target) == "autosave-3.json":
        os._exit(75)

save_store_module.os.replace = replace_then_terminate
store = SaveStore(sys.argv[1])
world = World(datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc))
world.advance(20)
store.autosave(world, keep=3)
"""
        env = os.environ.copy()
        source_dir = str(Path(__file__).resolve().parents[1] / "src")
        env["PYTHONPATH"] = source_dir + os.pathsep + env.get("PYTHONPATH", "")
        result = subprocess.run(
            [sys.executable, "-c", script, self.temp.name],
            cwd=Path(__file__).resolve().parents[1],
            env=env,
            check=False,
            timeout=30,
        )
        self.assertEqual(result.returncode, 75)

        # Interrupt rollback itself after one restored file. The staged copies
        # remain intact, so a later recovery must be able to repeat the work.
        recovery_script = """
import os
import sys
from lifesim import SaveStore

real_replace = os.replace
def replace_then_terminate(source, target):
    real_replace(source, target)
    if os.path.basename(target) == "autosave-2.json":
        os._exit(76)

os.replace = replace_then_terminate
SaveStore(sys.argv[1]).list_slots()
"""
        recovery_result = subprocess.run(
            [sys.executable, "-c", recovery_script, self.temp.name],
            cwd=Path(__file__).resolve().parents[1],
            env=env,
            check=False,
            timeout=30,
        )
        self.assertEqual(recovery_result.returncode, 76)

        # A read-only slot listing performs journal recovery before exposing
        # metadata; the operation can therefore be safely retried after a kill.
        slots = self.store.list_slots()
        self.assertEqual(
            {slot["slot_id"] for slot in slots if slot["slot_id"].startswith("autosave-")},
            {"autosave-1", "autosave-2", "autosave-3"},
        )
        for index, expected_clock in before.items():
            self.assertEqual(self.store.load_slot(f"autosave-{index}").clock, expected_clock)
        self.assertFalse(Path(self.temp.name, ".autosave-rotation.json").exists())
        self.assertFalse(Path(self.temp.name, ".autosave-rotation-stage").exists())

    def test_autosave_rotation_rejects_malformed_journal_without_mutating_slots(self):
        journal, stage = self.store._autosave_rotation_paths()
        stage.mkdir()
        target = Path(self.temp.name, "autosave-1.json")
        target.write_text("existing-content", encoding="utf-8")
        journal.write_text("{not-json", encoding="utf-8")

        with self.assertRaisesRegex(SaveIntegrityError, "journal cannot be read"):
            self.store.list_slots()

        self.assertEqual(target.read_text(encoding="utf-8"), "existing-content")
        self.assertTrue(journal.exists())
        self.assertTrue(stage.is_dir())

    def test_autosave_rotation_rejects_missing_staging_directory(self):
        journal, _ = self.store._autosave_rotation_paths()
        journal.write_text(
            json.dumps({"version": 1, "files": []}), encoding="utf-8"
        )

        with self.assertRaisesRegex(SaveIntegrityError, "staging data is missing"):
            self.store.list_slots()

        self.assertTrue(journal.exists())

    def test_autosave_rotation_rejects_missing_staged_file_without_overwrite(self):
        journal, stage = self.store._autosave_rotation_paths()
        stage.mkdir()
        journal.write_text(
            json.dumps({"version": 1, "files": ["autosave-1.json"]}),
            encoding="utf-8",
        )
        target = Path(self.temp.name, "autosave-1.json")
        target.write_text("current-content", encoding="utf-8")

        with self.assertRaisesRegex(SaveIntegrityError, "recovery copy is missing"):
            self.store.list_slots()

        self.assertEqual(target.read_text(encoding="utf-8"), "current-content")
        self.assertTrue(journal.exists())

    def test_autosave_rotation_preflights_all_staged_files_before_mutating_slots(self):
        journal, stage = self.store._autosave_rotation_paths()
        stage.mkdir()
        (stage / "autosave-1.json").write_text("staged-generation-1", encoding="utf-8")
        journal.write_text(
            json.dumps({
                "version": 1,
                "files": ["autosave-1.json", "autosave-2.json"],
            }),
            encoding="utf-8",
        )
        first = Path(self.temp.name, "autosave-1.json")
        second = Path(self.temp.name, "autosave-2.json")
        first.write_text("current-generation-1", encoding="utf-8")
        second.write_text("current-generation-2", encoding="utf-8")

        with self.assertRaisesRegex(SaveIntegrityError, "recovery copy is missing"):
            self.store.list_slots()

        self.assertEqual(first.read_text(encoding="utf-8"), "current-generation-1")
        self.assertEqual(second.read_text(encoding="utf-8"), "current-generation-2")
        self.assertTrue(journal.exists())
        self.assertTrue(stage.is_dir())

    def test_autosave_rotation_recovers_legacy_version_one_journal(self):
        journal, stage = self.store._autosave_rotation_paths()
        stage.mkdir()
        (stage / "autosave-1.json").write_bytes(b"legacy-original-generation")
        journal.write_text(
            json.dumps({"version": 1, "files": ["autosave-1.json"]}),
            encoding="utf-8",
        )
        target = Path(self.temp.name, "autosave-1.json")
        target.write_bytes(b"partially-rotated-generation")

        self.store.list_slots()

        self.assertEqual(target.read_bytes(), b"legacy-original-generation")
        self.assertFalse(journal.exists())
        self.assertFalse(stage.exists())

    def test_autosave_rotation_rejects_modified_staged_copy_before_mutating_slots(self):
        journal, stage = self.store._autosave_rotation_paths()
        stage.mkdir()
        staged = stage / "autosave-1.json"
        staged.write_bytes(b"original-staged-generation")
        journal.write_text(
            json.dumps({
                "version": 2,
                "files": ["autosave-1.json"],
                "checksums": {
                    "autosave-1.json": self.store._file_sha256(staged),
                },
            }),
            encoding="utf-8",
        )
        staged.write_bytes(b"tampered-staged-generation")
        target = Path(self.temp.name, "autosave-1.json")
        target.write_bytes(b"current-live-generation")

        with self.assertRaisesRegex(SaveIntegrityError, "recovery copy checksum mismatch"):
            self.store.list_slots()

        self.assertEqual(target.read_bytes(), b"current-live-generation")
        self.assertTrue(journal.exists())
        self.assertEqual(staged.read_bytes(), b"tampered-staged-generation")

    def test_autosave_rotation_preflights_destination_types_before_mutating_slots(self):
        journal, stage = self.store._autosave_rotation_paths()
        stage.mkdir()
        (stage / "autosave-1.json").write_text("staged-generation-1", encoding="utf-8")
        (stage / "autosave-2.json").write_text("staged-generation-2", encoding="utf-8")
        journal.write_text(
            json.dumps({
                "version": 1,
                "files": ["autosave-1.json", "autosave-2.json"],
            }),
            encoding="utf-8",
        )
        first = Path(self.temp.name, "autosave-1.json")
        second = Path(self.temp.name, "autosave-2.json")
        first.write_text("current-generation-1", encoding="utf-8")
        second.mkdir()

        with self.assertRaisesRegex(SaveIntegrityError, "not a regular file"):
            self.store.list_slots()

        self.assertEqual(first.read_text(encoding="utf-8"), "current-generation-1")
        self.assertTrue(second.is_dir())
        self.assertTrue(journal.exists())
        self.assertTrue(stage.is_dir())

    def test_autosave_rotation_staging_disk_full_preserves_generations(self):
        world = make_world()
        for minute in (0, 1, 2):
            world.advance(1 if minute else 0)
            self.store.autosave(world, keep=3)
        before = {
            index: self.store.load_slot(f"autosave-{index}").clock
            for index in range(1, 4)
        }
        journal, stage = self.store._autosave_rotation_paths()

        with patch(
            "lifesim.save_store.shutil.copy2",
            side_effect=OSError(errno.ENOSPC, "simulated full disk while staging"),
        ):
            with self.assertRaises(OSError) as raised:
                self.store.autosave(make_world(), keep=3)

        self.assertEqual(raised.exception.errno, errno.ENOSPC)
        self.assertFalse(journal.exists())
        self.assertTrue(stage.is_dir())
        self.store.list_slots()
        self.assertFalse(stage.exists())
        for index, expected_clock in before.items():
            self.assertEqual(self.store.load_slot(f"autosave-{index}").clock, expected_clock)

    def test_autosave_recovery_disk_full_retains_journal_for_retry(self):
        world = make_world()
        self.store.autosave(world, keep=3)
        journal, stage = self.store._autosave_rotation_paths()
        with self.store._writer_lock():
            self.store._begin_autosave_rotation_unlocked()
        target = Path(self.temp.name, "autosave-1.json")
        target.write_text("current-damaged-content", encoding="utf-8")

        with patch(
            "lifesim.save_store.os.fsync",
            side_effect=OSError(errno.ENOSPC, "simulated full disk during rollback"),
        ):
            with self.assertRaises(OSError) as raised:
                self.store.list_slots()

        self.assertEqual(raised.exception.errno, errno.ENOSPC)
        self.assertTrue(journal.exists())
        self.assertTrue(stage.is_dir())
        self.assertEqual(target.read_text(encoding="utf-8"), "current-damaged-content")

        # A later attempt can use the preserved staged original and finish rollback.
        self.store.list_slots()
        self.assertFalse(journal.exists())
        self.assertFalse(stage.exists())
        self.assertEqual(self.store.load_slot("autosave-1").clock, world.clock)

    def test_manual_slots_are_independent(self):
        world = make_world()
        self.store.save_slot("manual-1", world)
        world.advance(10)
        self.store.save_slot("manual-2", world)
        self.assertNotEqual(self.store.load_slot("manual-1").clock, self.store.load_slot("manual-2").clock)

    def test_slot_ids_reject_windows_reserved_device_names(self):
        for slot_id in ("CON","aux","COM1","lpt9","NUL"):
            with self.subTest(slot_id=slot_id):
                with self.assertRaisesRegex(ValueError,"reserved by Windows"):
                    self.store.save_slot(slot_id, make_world())

    def test_slot_ids_are_case_insensitive_across_platforms(self):
        world = make_world()
        self.store.save_slot("QuickSlot", world)
        world.advance(5)
        result = self.store.save_slot("quickslot", world)

        self.assertEqual(result["slot_id"], "QuickSlot")
        self.assertEqual(self.store.load_slot("QUICKSLOT").clock, world.clock)
        self.assertEqual([slot["slot_id"] for slot in self.store.list_slots()], ["QuickSlot"])

    def test_slot_case_collisions_are_rejected_instead_of_overwriting(self):
        self.store.save_slot("CaseSlot", make_world())
        primary = Path(self.temp.name, "CaseSlot.json")
        duplicate = Path(self.temp.name, "caseslot.json")
        if duplicate.exists() and primary.samefile(duplicate):
            self.skipTest("case-insensitive filesystems cannot store two case-only filenames")
        duplicate.write_text(primary.read_text(encoding="utf-8"), encoding="utf-8")

        with self.assertRaisesRegex(ValueError,"case-insensitive slot names"):
            self.store.load_slot("CASESLOT")
        self.assertEqual(
            [slot["status"] for slot in self.store.list_slots()],
            ["case_conflict","case_conflict"],
        )

    def test_backup_only_slot_lookup_is_case_insensitive(self):
        world = make_world()
        self.store.save_slot("MixedCase", world)
        world.advance(5)
        self.store.save_slot("MixedCase", world)
        Path(self.temp.name, "MixedCase.json").unlink()

        restored = self.store.load_slot("mixedcase")
        self.assertEqual(restored.clock, datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc))
        self.assertEqual(self.store.last_recovery, "backup")

    def test_slot_ids_reject_path_traversal(self):
        with self.assertRaises(ValueError):
            self.store.save_slot("../outside", make_world())
        with self.assertRaises(ValueError):
            self.store.load_slot("")

    def test_list_slots_reports_valid_metadata(self):
        self.store.save_slot("manual-1", make_world())
        slots = self.store.list_slots()
        self.assertEqual(len(slots), 1)
        self.assertEqual(slots[0]["slot_id"], "manual-1")
        self.assertEqual(slots[0]["status"], "valid")

    def test_list_slots_reports_backup_only_slot_as_recoverable(self):
        world = make_world()
        self.store.save_slot("manual-1", world)
        world.advance(5)
        self.store.save_slot("manual-1", world)
        Path(self.temp.name, "manual-1.json").unlink()

        slots = self.store.list_slots()

        self.assertEqual(len(slots), 1)
        self.assertEqual(slots[0]["slot_id"], "manual-1")
        self.assertEqual(slots[0]["generation"], 1)
        self.assertEqual(slots[0]["status"], "backup_recoverable")
        self.assertTrue(slots[0]["has_backup"])

    def test_list_slots_reports_recovery_when_primary_is_corrupt(self):
        world = make_world()
        self.store.save_slot("manual-1", world)
        world.advance(5)
        self.store.save_slot("manual-1", world)
        Path(self.temp.name, "manual-1.json").write_text("{broken", encoding="utf-8")

        slots = self.store.list_slots()

        self.assertEqual(len(slots), 1)
        self.assertEqual(slots[0]["generation"], 1)
        self.assertEqual(slots[0]["status"], "recoverable_from_backup")
        self.assertTrue(slots[0]["has_backup"])

    def test_delete_slot_removes_primary_and_backup(self):
        world = make_world()
        self.store.save_slot("manual-1", world)
        self.store.save_slot("manual-1", world)
        self.assertTrue(self.store.delete_slot("manual-1"))
        self.assertFalse(self.store.delete_slot("manual-1"))
        self.assertEqual(self.store.list_slots(), [])

    def test_load_uses_backup_when_primary_is_missing(self):
        world = make_world()
        self.store.save_slot("manual-1", world)
        world.advance(1)
        self.store.save_slot("manual-1", world)
        Path(self.temp.name, "manual-1.json").unlink()
        restored = self.store.load_slot("manual-1")
        self.assertEqual(restored.clock, datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc))
        self.assertEqual(self.store.last_recovery, "backup")

    def test_autosave_retention_must_be_bounded(self):
        with self.assertRaises(ValueError):
            self.store.autosave(make_world(), keep=0)
        with self.assertRaises(ValueError):
            self.store.autosave(make_world(), keep=11)


if __name__ == "__main__":
    unittest.main()
