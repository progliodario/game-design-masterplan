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
from simulation_host import API_REVISION, BridgeApplication, PROTOCOL_VERSION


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
