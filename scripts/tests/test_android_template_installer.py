from __future__ import annotations

import tempfile
import unittest
import zipfile
from pathlib import Path

from production.godot.tools.install_android_templates import _ignore_jetifier_for_plugin


class AndroidTemplateJetifierTests(unittest.TestCase):
    def _template(self, root: Path, properties: str) -> Path:
        archive_path = root / "android_source.zip"
        with zipfile.ZipFile(archive_path, "w") as archive:
            archive.writestr("gradle.properties", properties)
            archive.writestr("gradlew", "#!/bin/sh\n")
            archive.writestr("build.gradle", "plugins {}\n")
            archive.writestr("settings.gradle", "rootProject.name='test'\n")
        return archive_path

    def _properties(self, archive_path: Path) -> str:
        with zipfile.ZipFile(archive_path) as archive:
            return archive.read("gradle.properties").decode("utf-8")

    def test_adds_ignore_rule_with_real_newlines(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = self._template(Path(directory), "org.gradle.jvmargs=-Xmx4g\nandroid.enableJetifier=true\n")
            _ignore_jetifier_for_plugin(archive)
            properties = self._properties(archive)
            self.assertIn("\nandroid.jetifier.ignorelist=LifeSimulationAndroidKernel\n", properties)
            self.assertNotIn("\\n", properties)
            self.assertEqual(properties.count("android.jetifier.ignorelist="), 1)
            self.assertTrue(properties.endswith("\n"))

    def test_preserves_existing_ignore_patterns_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = self._template(
                Path(directory),
                r"android.jetifier.ignorelist=com\.legacy\..*,OtherPlugin" + "\nandroid.enableJetifier=true\n",
            )
            _ignore_jetifier_for_plugin(archive)
            _ignore_jetifier_for_plugin(archive)
            properties = self._properties(archive)
            self.assertIn(r"android.jetifier.ignorelist=com\.legacy\..*,OtherPlugin,LifeSimulationAndroidKernel", properties)
            self.assertEqual(properties.count("android.jetifier.ignorelist="), 1)
            self.assertNotIn("\\n", properties)

    def test_rejects_duplicate_ignore_list_properties(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = self._template(
                Path(directory),
                "android.jetifier.ignorelist=First\nandroid.jetifier.ignorelist=Second\n",
            )
            with self.assertRaisesRegex(ValueError, "duplicate Jetifier"):
                _ignore_jetifier_for_plugin(archive)

    def test_preserves_other_gradle_template_entries(self):
        with tempfile.TemporaryDirectory() as directory:
            archive = self._template(Path(directory), "android.useAndroidX=true\n")
            _ignore_jetifier_for_plugin(archive)
            with zipfile.ZipFile(archive) as patched:
                self.assertEqual(patched.read("gradlew"), b"#!/bin/sh\n")
                self.assertEqual(patched.read("build.gradle"), b"plugins {}\n")
                self.assertEqual(patched.read("settings.gradle"), b"rootProject.name='test'\n")


if __name__ == "__main__":
    unittest.main()
