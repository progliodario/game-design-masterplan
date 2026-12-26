import unittest

from scripts.content_manifest import validate_manifest


def asset(**updates):
    item = {
        "id": "building.market",
        "name": "Market",
        "category": "building",
        "source_type": "original",
        "creator": "LIFE SIMULATION WORLD",
        "source_uri": "",
        "license_id": "PROJECT_ORIGINAL",
        "attribution": "none",
        "status": "draft",
        "platforms": ["windows", "android"],
        "dependencies": [],
        "version": "1.0.0",
    }
    item.update(updates)
    return item


class ContentManifestTests(unittest.TestCase):
    def test_empty_catalogue_is_valid(self):
        self.assertEqual(validate_manifest({"schema_version": 1, "assets": []}), [])

    def test_original_asset_is_valid(self):
        self.assertEqual(validate_manifest({"schema_version": 1, "assets": [asset()]}), [])

    def test_third_party_requires_source_and_specific_license(self):
        item = asset(
            source_type="third_party",
            source_uri="https://example.org/a",
            license_id="CC0-1.0",
        )
        self.assertEqual(validate_manifest({"schema_version": 1, "assets": [item]}), [])

    def test_duplicate_ids_are_case_insensitive(self):
        errors = validate_manifest(
            {"schema_version": 1, "assets": [asset(), asset(id="BUILDING.MARKET")]}
        )
        self.assertTrue(any("duplicates" in error for error in errors))

    def test_unverified_license_is_rejected(self):
        item = asset(
            source_type="third_party",
            source_uri="https://example.org/a",
            license_id="unknown",
        )
        errors = validate_manifest({"schema_version": 1, "assets": [item]})
        self.assertTrue(any("verified third-party license" in error for error in errors))

    def test_invalid_third_party_url_is_rejected(self):
        item = asset(
            source_type="third_party",
            source_uri="../asset",
            license_id="CC-BY-4.0",
        )
        errors = validate_manifest({"schema_version": 1, "assets": [item]})
        self.assertTrue(any("absolute HTTP(S)" in error for error in errors))

    def test_unknown_dependency_and_self_reference_are_rejected(self):
        item = asset(dependencies=["missing.asset", "building.market"])
        errors = validate_manifest({"schema_version": 1, "assets": [item]})
        self.assertTrue(any("unknown asset" in error for error in errors))
        self.assertTrue(any("asset itself" in error for error in errors))

    def test_unknown_fields_and_platforms_are_rejected(self):
        item = asset(extra=True, platforms=["linux"])
        errors = validate_manifest({"schema_version": 1, "assets": [item]})
        self.assertTrue(any("unknown fields" in error for error in errors))
        self.assertTrue(any("windows/android" in error for error in errors))

    def test_boolean_schema_version_is_rejected(self):
        self.assertTrue(validate_manifest({"schema_version": True, "assets": []}))

    def test_non_object_record_is_rejected(self):
        self.assertTrue(validate_manifest({"schema_version": 1, "assets": [None]}))

    def test_malformed_urls_are_rejected_without_raising(self):
        malformed_urls = ("https://[::1", "https://example.org:invalid", "https://:443/path")
        for source_type in ("original", "third_party"):
            for source_uri in malformed_urls:
                with self.subTest(source_type=source_type, source_uri=source_uri):
                    item = asset(
                        source_type=source_type,
                        source_uri=source_uri,
                        license_id="CC-BY-4.0",
                    )
                    errors = validate_manifest({"schema_version": 1, "assets": [item]})
                    self.assertTrue(any("absolute HTTP(S)" in error for error in errors))

    def test_unverified_license_placeholder_ignores_surrounding_whitespace(self):
        item = asset(
            source_type="third_party",
            source_uri="https://example.org/a",
            license_id="  UNKNOWN  ",
        )
        errors = validate_manifest({"schema_version": 1, "assets": [item]})
        self.assertTrue(any("verified third-party license" in error for error in errors))

    def test_unhashable_enum_values_are_rejected_without_crashing(self):
        item = asset(source_type=[], status={})
        self.assertTrue(validate_manifest({"schema_version": 1, "assets": [item]}))


if __name__ == "__main__":
    unittest.main()
