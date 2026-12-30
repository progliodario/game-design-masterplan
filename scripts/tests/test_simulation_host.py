"""Unit tests for the transport-neutral SimulationBridge host application."""
from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "prototype" / "reference_sim" / "src"))
sys.path.insert(0, str(ROOT / "production" / "godot" / "tools"))

import simulation_sidecar
from lifesim.engine_bridge import SimulationBridge
from lifesim.scenarios import build_demo_world
from simulation_host import API_REVISION, BridgeApplication, PLAYER_PERSON_ID, PROTOCOL_VERSION


class SimulationHostTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.token = "life-simulation-world-test-token-2026"
        self.app = BridgeApplication(self.temp_dir.name, self.token, transport="in-process")

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def request(self, method: str, params: dict | None = None, token: str | None = None) -> dict:
        return self.app.dispatch({
            "id": "test-1",
            "token": self.token if token is None else token,
            "method": method,
            "params": {} if params is None else params,
        })

    def test_hello_reports_embedded_transport_and_contract(self) -> None:
        response = self.request("hello")
        self.assertTrue(response["ok"])
        self.assertEqual(response["result"]["transport"], "in-process")
        self.assertEqual(response["result"]["protocol_version"], PROTOCOL_VERSION)
        self.assertEqual(response["result"]["api_revision"], API_REVISION)
        self.assertIn("save_slot", response["result"]["methods"])

    def test_desktop_sidecar_reuses_the_shared_dispatcher(self) -> None:
        self.assertIs(simulation_sidecar.BridgeApplication, BridgeApplication)
        self.assertEqual(simulation_sidecar.PROTOCOL_VERSION, PROTOCOL_VERSION)
        self.assertEqual(simulation_sidecar.API_REVISION, API_REVISION)

    def test_social_context_is_available_through_the_shared_host_allowlist(self) -> None:
        context = self.request("read_social_context", {
            "actor_id": PLAYER_PERSON_ID,
            "target_id": "resident-luca",
            "channel": "in_person",
        })
        self.assertTrue(context["ok"])
        self.assertTrue(context["result"]["co_located"])
        self.assertEqual(context["result"]["actor"]["person_id"], PLAYER_PERSON_ID)
        self.assertEqual(context["result"]["target"]["name"], "Luca")
        self.assertTrue(next(
            item for item in context["result"]["options"] if item["action_id"] == "greet"
        )["available"])
        self.assertIn("read_social_context", self.request("hello")["result"]["methods"])

    def test_accessible_storage_lists_location_bound_personal_containers(self) -> None:
        home = self.request("read_accessible_storage_containers", {"actor_id": PLAYER_PERSON_ID})
        self.assertTrue(home["ok"])
        self.assertEqual(home["result"]["building_id"], "building-residence-a")
        home_ids = {item["container_id"] for item in home["result"]["containers"]}
        self.assertEqual(home_ids, {"container-player-pantry", "container-player-cupboard"})
        self.assertNotIn("container-player-market-locker", home_ids)

        moved = self.request("dispatch_command", {
            "command_id": "host-storage-move-market",
            "actor_id": PLAYER_PERSON_ID,
            "action": "register_presence",
            "target_id": "node-market",
            "arguments": {},
        })
        self.assertTrue(moved["ok"])
        self.assertTrue(moved["result"]["success"])
        market = self.request("read_accessible_storage_containers", {"actor_id": PLAYER_PERSON_ID})
        self.assertTrue(market["ok"])
        self.assertEqual(market["result"]["building_id"], "building-market")
        self.assertEqual(
            [item["container_id"] for item in market["result"]["containers"]],
            ["container-player-market-locker"],
        )
        remote = self.request("read_storage_container", {
            "actor_id": PLAYER_PERSON_ID, "container_id": "container-player-pantry",
        })
        self.assertFalse(remote["ok"])
        self.assertIn("container building", remote["error"]["message"])

    def test_player_activity_command_advances_the_authoritative_activity_over_transport(self) -> None:
        person = self.request("read_person", {"person_id": PLAYER_PERSON_ID})
        self.assertTrue(person["ok"])
        self.assertEqual(person["result"]["home_id"], "building-residence-a")
        before_stress = person["result"]["needs"]["stress"]
        started = self.request("dispatch_command", {
            "command_id": "host-player-relax-activity",
            "actor_id": PLAYER_PERSON_ID,
            "action": "start_activity",
            "target_id": None,
            "arguments": {
                "activity_id": "relax",
                "duration_minutes": 30,
                "need_relief": {"stress": 24, "social": 8},
            },
        })
        self.assertTrue(started["ok"])
        self.assertTrue(started["result"]["success"])
        self.assertEqual(started["result"]["result"]["activity"]["remaining_minutes"], 30)
        advanced = self.request("advance_world", {"minutes": 30})
        self.assertTrue(advanced["ok"])
        after = self.request("read_person", {"person_id": PLAYER_PERSON_ID})
        self.assertTrue(after["ok"])
        self.assertIsNone(after["result"]["current_activity"])
        self.assertEqual(after["result"]["needs"]["stress"], max(0, before_stress - 24))
        self.assertEqual(after["result"]["needs"]["social"], max(0, person["result"]["needs"]["social"] - 8))
        saved = self.request("save_slot", {"slot_id": "player-activity-home"})
        self.assertTrue(saved["ok"])
        loaded = self.request("load_slot", {"slot_id": "player-activity-home"})
        self.assertTrue(loaded["ok"])
        restored = self.request("read_person", {"person_id": PLAYER_PERSON_ID})
        self.assertTrue(restored["ok"])
        self.assertEqual(restored["result"]["home_id"], "building-residence-a")

    def test_player_person_is_seeded_and_survives_kernel_slot_round_trip(self) -> None:
        initial = self.request("read_person", {"person_id": PLAYER_PERSON_ID})
        self.assertTrue(initial["ok"])
        person = initial["result"]
        self.assertEqual(person["person_id"], PLAYER_PERSON_ID)
        self.assertEqual(person["name"], "Protagonista")
        self.assertEqual(person["money_cents"], 5000)
        self.assertEqual(person["location_id"], "node-residence-a")
        self.assertEqual(person["needs"]["hunger"], 24)
        self.assertEqual(person["energy"], 82)

        saved = self.request("save_slot", {"slot_id": "slot-player"})
        self.assertTrue(saved["ok"])
        advanced = self.request("advance_world", {"minutes": 60})
        self.assertTrue(advanced["ok"])
        loaded = self.request("load_slot", {"slot_id": "slot-player"})
        self.assertTrue(loaded["ok"])
        restored = self.request("read_person", {"person_id": PLAYER_PERSON_ID})
        self.assertTrue(restored["ok"])
        self.assertEqual(restored["result"], person)

    def test_shop_catalog_is_exposed_through_the_shared_authenticated_host(self) -> None:
        response = self.request("read_shop_catalog", {
            "actor_id": PLAYER_PERSON_ID,
            "business_id": "business-market",
        })
        self.assertTrue(response["ok"])
        self.assertEqual(response["result"]["business_id"], "business-market")
        self.assertTrue(response["result"]["is_open"])
        groceries = next(item for item in response["result"]["products"] if item["product_id"] == "product-groceries")
        self.assertEqual(groceries["unit_price_cents"], 300)
        self.assertEqual(groceries["stock_quantity"], 80)
        self.assertIn("read_shop_catalog", self.request("hello")["result"]["methods"])

    def test_player_inventory_read_model_includes_kernel_product_weight_and_capacity(self) -> None:
        initial = self.request("read_person", {"person_id": PLAYER_PERSON_ID})
        self.assertTrue(initial["ok"])
        self.assertEqual(initial["result"]["inventory_items"], [])
        self.assertEqual(initial["result"]["carried_weight_grams"], 0)
        self.assertGreater(initial["result"]["carry_capacity_grams"], 0)

        purchased = self.request("dispatch_command", {
            "command_id": "host-inventory-water-purchase",
            "actor_id": PLAYER_PERSON_ID,
            "action": "purchase_product",
            "target_id": "business-market",
            "arguments": {"product_id": "product-water", "quantity": 2},
        })
        self.assertTrue(purchased["ok"])
        self.assertTrue(purchased["result"]["success"])
        refreshed = self.request("read_person", {"person_id": PLAYER_PERSON_ID})
        self.assertTrue(refreshed["ok"])
        model = refreshed["result"]
        self.assertEqual(model["inventory"]["product-water"], 2)
        water = next(item for item in model["inventory_items"] if item["product_id"] == "product-water")
        self.assertEqual(water["quantity"], 2)
        self.assertEqual(water["weight_grams"], 500)
        self.assertEqual(water["need_relief"]["thirst"], 30)
        self.assertEqual(model["carried_weight_grams"], 1000)

    def test_player_pantry_round_trip_is_kernel_authoritative_and_idempotent(self) -> None:
        pantry = self.request("read_storage_container", {
            "actor_id": PLAYER_PERSON_ID, "container_id": "container-player-pantry",
        })
        self.assertTrue(pantry["ok"])
        self.assertEqual(pantry["result"]["name"], "Dispensa di casa")
        self.assertEqual(pantry["result"]["items"], [])
        self.assertEqual(pantry["result"]["capacity_grams"], 50000)

        purchased = self.request("dispatch_command", {
            "command_id": "pantry-water-purchase", "actor_id": PLAYER_PERSON_ID,
            "action": "purchase_product", "target_id": "business-market",
            "arguments": {"product_id": "product-water", "quantity": 3},
        })
        self.assertTrue(purchased["result"]["success"])
        stored = self.request("dispatch_command", {
            "command_id": "pantry-water-store", "actor_id": PLAYER_PERSON_ID,
            "action": "store_product", "target_id": "container-player-pantry",
            "arguments": {"product_id": "product-water", "quantity": 2},
        })
        self.assertTrue(stored["result"]["success"])
        replay = self.request("dispatch_command", {
            "command_id": "pantry-water-store", "actor_id": PLAYER_PERSON_ID,
            "action": "store_product", "target_id": "container-player-pantry",
            "arguments": {"product_id": "product-water", "quantity": 2},
        })
        self.assertTrue(replay["result"]["replayed"])
        self.assertEqual(self.request("read_person", {"person_id": PLAYER_PERSON_ID})["result"]["inventory"]["product-water"], 1)
        stocked = self.request("read_storage_container", {
            "actor_id": PLAYER_PERSON_ID, "container_id": "container-player-pantry",
        })
        self.assertEqual(stocked["result"]["items"][0]["quantity"], 2)
        self.assertEqual(stocked["result"]["stored_weight_grams"], 1000)

        # A committed world snapshot must retain the command receipt. Replaying
        # the same transfer after restore must not move the same units twice.
        saved = self.request("save_slot", {"slot_id": "pantry-idempotency"})
        self.assertTrue(saved["ok"])
        loaded = self.request("load_slot", {"slot_id": "pantry-idempotency"})
        self.assertTrue(loaded["ok"])
        restored_replay = self.request("dispatch_command", {
            "command_id": "pantry-water-store", "actor_id": PLAYER_PERSON_ID,
            "action": "store_product", "target_id": "container-player-pantry",
            "arguments": {"product_id": "product-water", "quantity": 2},
        })
        self.assertTrue(restored_replay["ok"])
        self.assertTrue(restored_replay["result"]["replayed"])
        restored_player = self.request("read_person", {"person_id": PLAYER_PERSON_ID})
        restored_pantry = self.request("read_storage_container", {
            "actor_id": PLAYER_PERSON_ID, "container_id": "container-player-pantry",
        })
        self.assertEqual(restored_player["result"]["inventory"]["product-water"], 1)
        self.assertEqual(restored_pantry["result"]["items"][0]["quantity"], 2)
        self.assertEqual(restored_pantry["result"]["stored_weight_grams"], 1000)

        taken = self.request("dispatch_command", {
            "command_id": "pantry-water-take", "actor_id": PLAYER_PERSON_ID,
            "action": "take_product", "target_id": "container-player-pantry",
            "arguments": {"product_id": "product-water", "quantity": 1},
        })
        self.assertTrue(taken["result"]["success"])
        self.assertEqual(self.request("read_person", {"person_id": PLAYER_PERSON_ID})["result"]["inventory"]["product-water"], 2)
        self.assertEqual(self.request("read_storage_container", {
            "actor_id": PLAYER_PERSON_ID, "container_id": "container-player-pantry",
        })["result"]["items"][0]["quantity"], 1)

    def test_private_pantry_rejects_other_people(self) -> None:
        denied = self.request("read_storage_container", {
            "actor_id": "resident-luca", "container_id": "container-player-pantry",
        })
        self.assertFalse(denied["ok"])
        self.assertEqual(denied["error"]["code"], "domain_error")

    def test_legacy_slot_without_player_is_backfilled_once(self) -> None:
        legacy_bridge = SimulationBridge(build_demo_world())
        self.app._persistence.save_slot("slot-legacy", legacy_bridge)
        loaded = self.request("load_slot", {"slot_id": "slot-legacy"})
        self.assertTrue(loaded["ok"])

        player = self.request("read_person", {"person_id": PLAYER_PERSON_ID})
        self.assertTrue(player["ok"])
        self.assertEqual(player["result"]["person_id"], PLAYER_PERSON_ID)
        self.assertEqual(player["result"]["money_cents"], 5000)

        self.assertFalse(self.app._bridge.ensure_person(
            # A second seed with the same stable ID must never reset saved state.
            __import__("lifesim").Person(PLAYER_PERSON_ID, "Replacement", money_cents=1)
        ))
        unchanged = self.request("read_person", {"person_id": PLAYER_PERSON_ID})
        self.assertEqual(unchanged["result"]["name"], "Protagonista")
        self.assertEqual(unchanged["result"]["money_cents"], 5000)

    def test_desktop_transport_remains_the_default(self) -> None:
        desktop = BridgeApplication(self.temp_dir.name, self.token)
        response = desktop.dispatch({
            "id": "desktop-hello",
            "token": self.token,
            "method": "hello",
            "params": {},
        })
        self.assertTrue(response["ok"])
        self.assertEqual(response["result"]["transport"], "loopback-jsonl")

    def test_authorization_and_method_allowlist_are_shared(self) -> None:
        unauthorized = self.request("read_clock", token="wrong-token")
        self.assertFalse(unauthorized["ok"])
        self.assertEqual(unauthorized["error"]["code"], "unauthorized")
        unsupported = self.request("execute_python")
        self.assertFalse(unsupported["ok"])
        self.assertEqual(unsupported["error"]["code"], "domain_error")

    def test_slot_round_trip_includes_kernel_owned_presentation_state(self) -> None:
        presentation = {
            "schema_version": 1,
            "player": {"person_id": PLAYER_PERSON_ID, "position": [2.0, 0.25, 5.0], "yaw": 0.4},
            "world_objects": {"main-door": {"is_open": True}},
        }
        saved = self.request("save_slot", {
            "slot_id": "slot-presentation",
            "presentation_state": presentation,
        })
        self.assertTrue(saved["ok"])
        self.assertEqual(saved["result"]["generation"], 1)

        loaded = self.request("load_slot", {"slot_id": "slot-presentation"})

        self.assertTrue(loaded["ok"])
        self.assertEqual(loaded["result"]["presentation_state"], presentation)
        self.assertEqual(loaded["result"]["recovery"], "primary")

    def test_missing_slot_has_a_stable_not_found_error(self) -> None:
        response = self.request("load_slot", {"slot_id": "slot-does-not-exist"})
        self.assertFalse(response["ok"])
        self.assertEqual(response["error"]["code"], "not_found")

    def test_clock_and_save_store_round_trip(self) -> None:
        clock = self.request("read_clock")
        self.assertTrue(clock["ok"])
        self.assertIsInstance(clock["result"], str)
        self.assertIn("T", clock["result"])
        self.assertTrue(clock["result"].endswith("+00:00"))
        saved = self.request("save_slot", {"slot_id": "slot-1"})
        self.assertTrue(saved["ok"])
        listed = self.request("list_slots")
        self.assertTrue(listed["ok"])
        loaded = self.request("load_slot", {"slot_id": "slot-1"})
        self.assertTrue(loaded["ok"])
        self.assertEqual(loaded["result"]["slot_id"], "slot-1")


if __name__ == "__main__":
    unittest.main()
