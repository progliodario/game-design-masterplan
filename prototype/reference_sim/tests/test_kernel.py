import json
import unittest
from datetime import datetime, timezone

from lifesim import World, Person


class KernelTests(unittest.TestCase):
    def setUp(self):
        self.world = World(datetime(2026, 1, 1, 8, 0, tzinfo=timezone.utc))
        self.world.add_person(Person("npc-1", "Ada", money_cents=2500,
                                     schedule=[{"time": "08:30", "activity": "commute"}]))
        self.world.add_person(Person("npc-2", "Luca", money_cents=1000))

    def test_duplicate_identity_rejected(self):
        with self.assertRaises(ValueError):
            self.world.add_person(Person("npc-1", "Duplicate"))

    def test_clock_is_independent_and_cannot_reverse(self):
        self.world.advance(30)
        self.assertEqual(self.world.clock.strftime("%H:%M"), "08:30")
        self.assertEqual(len(self.world.run_due_schedule()), 1)
        self.assertEqual(len(self.world.run_due_schedule()), 0)
        with self.assertRaises(ValueError):
            self.world.advance(-1)

    def test_relationship_is_directed_and_persistent_in_snapshot(self):
        self.world.set_relationship("npc-1", "npc-2", "trust", 70)
        self.assertEqual(self.world.relationships[("npc-1", "npc-2", "trust")], 70)
        self.assertNotIn(("npc-2", "npc-1", "trust"), self.world.relationships)
        snapshot = json.loads(self.world.to_json())
        self.assertEqual(snapshot["relationships"][0]["value"], 70)

    def test_transfer_is_atomic_on_insufficient_funds(self):
        with self.assertRaises(ValueError):
            self.world.transfer("npc-2", "npc-1", 1001, "test")
        self.assertEqual(self.world.people["npc-2"].money_cents, 1000)
        self.assertEqual(len(self.world.transactions), 0)

    def test_transfer_updates_both_balances_once(self):
        tx = self.world.transfer("npc-1", "npc-2", 500, "wage")
        self.assertEqual(tx.transaction_id, "txn-000001")
        self.assertEqual(self.world.people["npc-1"].money_cents, 2000)
        self.assertEqual(self.world.people["npc-2"].money_cents, 1500)
        self.assertEqual(len(self.world.transactions), 1)

    def test_event_requires_known_participants(self):
        with self.assertRaises(ValueError):
            self.world.emit("bad.event", "test", ("missing",))

    def test_snapshot_has_schema_and_causality(self):
        snapshot = self.world.snapshot()
        self.assertEqual(snapshot["schema_version"], 1)
        self.assertTrue(all(event["cause"] for event in snapshot["events"]))


if __name__ == "__main__":
    unittest.main()
