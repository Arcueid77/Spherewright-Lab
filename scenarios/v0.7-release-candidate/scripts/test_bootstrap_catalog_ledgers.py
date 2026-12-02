import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from bootstrap_catalog_ledgers import build
from verify_catalog_ledgers import recorded_item_use, verify


def envelope(collection, entries):
    return {"toolError": False, "response": {"success": True, "result":
        {"capturedAtGameTick": 123, collection: entries, "sessionId": "private-session"}}}


class CatalogLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="spherewright-catalog-test-")
        self.root = Path(self.temp.name)
        self.items = self.root / "items.json"
        self.techs = self.root / "techs.json"
        self.items.write_text(json.dumps(envelope("items", [
            {"itemId": 2, "name": "B|C"}, {"itemId": 1, "name": "A"}])), encoding="utf-8")
        self.techs.write_text(json.dumps(envelope("technologies", [
            {"techId": 3, "name": "T", "unlocked": True, "currentLevel": 2, "maximumLevel": 5}])), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def render(self):
        return build(self.items, self.techs, "a" * 40, "b" * 40, "0.10.35.29151")

    def test_seed_is_sorted_sanitized_and_never_claims_acceptance(self):
        items, techs = self.render()
        self.assertLess(items.index("| 1 | A |"), items.index("| 2 | B\\|C |"))
        self.assertIn("| 3 | T | 是 | 2 / 5 | 待核实 |", techs)
        self.assertNotIn("private-session", items + techs)
        self.assertNotIn("通过", items + techs)

    def test_duplicate_ids_and_missing_level_fail_closed(self):
        self.items.write_text(json.dumps(envelope("items", [
            {"itemId": 1, "name": "A"}, {"itemId": 1, "name": "B"}])), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate_id"):
            self.render()
        self.items.write_text(json.dumps(envelope("items", [{"itemId": 1, "name": "A"}])), encoding="utf-8")
        self.techs.write_text(json.dumps(envelope("technologies", [
            {"techId": 3, "name": "T", "unlocked": True, "currentLevel": 2}])), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "level_unavailable"):
            self.render()

    def test_cli_refuses_to_overwrite_existing_evidence(self):
        dest = self.root / "ledgers"
        cmd = [sys.executable, str(Path(__file__).with_name("bootstrap_catalog_ledgers.py")),
               "--items", str(self.items), "--technologies", str(self.techs),
               "--item-source", "a" * 40, "--tech-source", "b" * 40,
               "--native-version", "0.10.35.29151", "--output-directory", str(dest)]
        subprocess.run(cmd, check=True, capture_output=True)
        original = (dest / "item-ledger.md").read_bytes()
        result = subprocess.run(cmd, capture_output=True)
        self.assertNotEqual(0, result.returncode)
        self.assertEqual(original, (dest / "item-ledger.md").read_bytes())

    def test_coverage_and_exclusions_cannot_silently_disappear(self):
        dest = self.root / "ledgers"
        dest.mkdir()
        (dest / "catalog-identities.json").write_text(json.dumps(
            {"items": {"ids": [1]}, "technologies": {"ids": [3]}}), encoding="utf-8")
        item = dest / "item-ledger.md"
        item.write_text("| 1 | A | 待判定 | 未证 |\n", encoding="utf-8")
        (dest / "technology-ledger.md").write_text("| 3 | T | 是 | 2 / 5 | 待核实 |\n", encoding="utf-8")
        self.assertEqual({"items": 1, "technologies": 1}, verify(dest))
        item.write_text("", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "coverage_changed"):
            verify(dest)
        item.write_text("| 1 | A | 排除 | 未证 |\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "reason_missing"):
            verify(dest)
        item.write_text("| 1 | A | 纳入 | 已使用 |\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "evidence_link_missing"):
            verify(dest)

    def test_pending_use_with_catalog_link_does_not_count_as_use(self):
        (self.root / "item-ledger.md").write_text(
            "| 1 | A | 纳入 | 实际使用未证。 [原生配方](catalog.md) |\n"
            "| 2 | B | 纳入 | 实际运输 1 个，末端未证。 [原回执](transport.md) |\n",
            encoding="utf-8",
        )
        self.assertEqual(
            {"inScope": 2, "withRecordedUse": 1, "pendingItemIds": [1], "unclassifiedItemIds": []},
            recorded_item_use(self.root),
        )


if __name__ == "__main__":
    unittest.main()
