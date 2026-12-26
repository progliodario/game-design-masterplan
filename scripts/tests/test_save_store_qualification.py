import tempfile, unittest
from pathlib import Path
from scripts.save_store_qualification import build_report, validate_workspace

class SaveStoreQualificationHarnessTests(unittest.TestCase):
    def test_workspace_must_exist_and_be_a_directory(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaisesRegex(ValueError,"existing directory"): validate_workspace(str(Path(root)/"missing"))
            file=Path(root)/"file"; file.write_text("x",encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"existing directory"): validate_workspace(str(file))
    def test_workspace_rejects_symbolic_link(self):
        with tempfile.TemporaryDirectory() as root:
            target=Path(root)/"target"; target.mkdir(); link=Path(root)/"link"
            try: link.symlink_to(target,target_is_directory=True)
            except (OSError,NotImplementedError): self.skipTest("symbolic links unavailable")
            with self.assertRaisesRegex(ValueError,"symbolic link"): validate_workspace(str(link))
    def test_workspace_returns_resolved_directory(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root); self.assertEqual(validate_workspace(str(path)),path.resolve())
    def test_report_separates_process_crashes_from_power_loss(self):
        report=build_report(filesystem_label="test-fs",device_label="device",scratch_retained=False,
            return_code=0,timed_out=False,output=("test_abrupt_process_exit_after_replace_keeps_new_save_and_previous_backup ... ok\n"
                "test_abrupt_exit_during_autosave_rotation_restores_previous_generations ... ok\n"
                "Ran 43 tests in 1.0s\nOK\n"),started_at="a",finished_at="b")
        self.assertEqual(report["result"]["status"],"passed")
        self.assertEqual(report["workload"]["test_count_reported_by_unittest"],43)
        self.assertFalse(report["evidence_limits"]["physical_power_loss_tested"])
        self.assertTrue(report["workload"]["process_crash_coverage_complete"])
        self.assertEqual(len(report["workload"]["observed_process_crash_tests"]),2)
    def test_missing_crash_regression_is_not_reported_as_pass(self):
        report=build_report(filesystem_label="fs",device_label="",scratch_retained=False,
            return_code=0,timed_out=False,output="Ran 41 tests in 1.0s\\nOK",
            started_at="a",finished_at="b")
        self.assertEqual(report["result"]["status"],"failed")
        self.assertFalse(report["result"]["required_coverage_complete"])
        self.assertEqual(len(report["workload"]["missing_process_crash_tests"]),2)
    def test_failures_and_timeouts_are_not_passes(self):
        base=dict(filesystem_label="fs",device_label="",scratch_retained=False,started_at="a",finished_at="b")
        failed=build_report(**base,return_code=1,timed_out=False,output="FAILED")
        timeout=build_report(**base,return_code=None,timed_out=True,output="")
        self.assertEqual(failed["result"]["status"],"failed")
        self.assertEqual(timeout["result"]["status"],"timed_out")
if __name__=="__main__": unittest.main()
