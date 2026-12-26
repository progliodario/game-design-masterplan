import unittest

from scripts.run_targeted_tests import ALL_TARGETS, select_test_targets


class TargetedTestSelectionTests(unittest.TestCase):
    def test_documentation_only_changes_select_no_runtime_tests(self):
        self.assertEqual(
            select_test_targets(["README.md", "docs/75_example.md", "project-state.json"]),
            (),
        )

    def test_save_store_change_selects_only_save_store_module(self):
        self.assertEqual(
            select_test_targets(["prototype/reference_sim/src/lifesim/save_store.py"]),
            ("save-store",),
        )

    def test_domain_and_bridge_changes_select_kernel_module(self):
        self.assertEqual(
            select_test_targets([
                "prototype/reference_sim/src/lifesim/kernel.py",
                "prototype/reference_sim/src/lifesim/engine_bridge.py",
                "prototype/reference_sim/src/lifesim/dependencies.py",
            ]),
            ("kernel",),
        )

    def test_test_module_changes_select_the_corresponding_group(self):
        self.assertEqual(
            select_test_targets([
                "prototype/reference_sim/tests/test_save_store.py",
                "prototype/reference_sim/tests/test_scenarios.py",
            ]),
            ("save-store", "scenario"),
        )

    def test_unknown_reference_test_module_fails_safe_to_all_domain_groups(self):
        self.assertEqual(
            select_test_targets(["prototype/reference_sim/tests/test_new_domain.py"]),
            ("kernel", "save-store", "scenario"),
        )

    def test_unknown_python_source_fails_safe_to_all_groups(self):
        self.assertEqual(select_test_targets(["prototype/other/new_module.py"]), ALL_TARGETS)

    def test_script_changes_select_script_contract_tests(self):
        self.assertEqual(
            select_test_targets(["scripts/project_snapshot.py"]),
            ("scripts",),
        )

    def test_demo_changes_select_scenario_tests(self):
        self.assertEqual(
            select_test_targets(["prototype/reference_sim/run_demo.py"]),
            ("scenario",),
        )


if __name__ == "__main__":
    unittest.main()
