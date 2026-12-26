import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from bootstrap_catalog_ledgers import build
from verify_catalog_ledgers import recorded_item_use, verify, verify_item_use_observations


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

    def test_item_use_observation_requires_exact_capture_hash_and_saved_coverage(self):
        evidence_name = "item-use-observation-2026-12-26-2317.json"
        (self.root / "item-ledger.md").write_text(
            f"| 2317 | Quantum Chemical Plant | 纳入 | Native use proven. [Evidence]({evidence_name}) |\n",
            encoding="utf-8",
        )
        evidence = {
            "sourceSha": "7e6b399f57b04d86df4bbfcc373917b1fea08886",
            "nativeVersion": "0.10.35.29659",
            "qualification": "isolated trial observation only",
            "nativeRpcCaptureSha256": "A" * 64,
            "supportingNativeRpcCaptures": [
                {"role": "factory_work_samples", "sha256": "B" * 64},
                {"role": "paired_factory_sorter_and_production_window", "sha256": "C" * 64},
                {"role": "normal_save_terminal", "sha256": "D" * 64},
                {"role": "healthy_same_world_save_readback", "sha256": "E" * 64},
            ],
            "observations": [{
                "itemId": 2317,
                "actionKind": "native_upgrade_and_factory_operation",
                "entityId": 760,
                "sourceItemId": 2309,
                "resultItemId": 2317,
                "recipeId": 25,
                "filterItemId": 0,
                "verifiedConnectionCount": 3,
                "bufferStatePreserved": True,
                "terminalState": "completed",
                "succeeded": True,
                "originalTaskBound": True,
                "terminalGameTick": 100,
                "latestUsageGameTick": 150,
                "coveredByVerifiedNormalSaveGameTick": 200,
                "healthySameWorldReadbackGameTick": 210,
                "readbackLastOwnedSaveGameTick": 200,
                "readbackWriteHealth": "healthy",
                "factoryWorkSamples": {
                    "sampleCount": 14, "workingSampleCount": 12,
                    "nonworkingSampleCount": 2, "observedProgressWraps": 2,
                    "lastSampleGameTick": 140,
                },
                "pairedProductionSamples": {
                    "producerEntityId": 760, "downstreamSorterEntityId": 766,
                    "pickTargetObjectId": 760, "insertTargetObjectId": 762,
                    "pairedSampleCount": 17, "producerWorkingSampleCount": 15,
                    "heldOutputItemId": 1117, "heldOutputCount": 1,
                    "heldOutputObservationCount": 5, "lastSampleGameTick": 145,
                },
                "nativePlanetProductionWindow": {
                    "itemId": 1117, "windowMinutes": 1, "producedCount": 17,
                    "consumedCount": 11, "capturedAtGameTick": 150,
                    "entityAttribution": "planet_level_window_correlated_with_paired_entity_reads",
                },
                "usageClassification": "item_2317_use_proven",
            }],
        }
        path = self.root / evidence_name
        path.write_text(json.dumps(evidence), encoding="utf-8")
        self.assertEqual({"checkedFiles": 1, "provenItemIds": [2317]},
                         verify_item_use_observations(self.root))

        broken = json.loads(json.dumps(evidence))
        broken["observations"][0]["coveredByVerifiedNormalSaveGameTick"] = 149
        path.write_text(json.dumps(broken), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "save_coverage_invalid"):
            verify_item_use_observations(self.root)

        broken = json.loads(json.dumps(evidence))
        del broken["observations"][0]["healthySameWorldReadbackGameTick"]
        path.write_text(json.dumps(broken), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "save_coverage_invalid"):
            verify_item_use_observations(self.root)

        for field in ("readbackLastOwnedSaveGameTick", "readbackWriteHealth",
                      "coveredByVerifiedNormalSaveGameTick"):
            broken = json.loads(json.dumps(evidence))
            del broken["observations"][0][field]
            path.write_text(json.dumps(broken), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "save_coverage_invalid"):
                verify_item_use_observations(self.root)

        broken = json.loads(json.dumps(evidence))
        del broken["supportingNativeRpcCaptures"]
        path.write_text(json.dumps(broken), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "operation_evidence_incomplete"):
            verify_item_use_observations(self.root)

        broken = json.loads(json.dumps(evidence))
        broken["supportingNativeRpcCaptures"] = broken["supportingNativeRpcCaptures"][:-1]
        path.write_text(json.dumps(broken), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "operation_evidence_incomplete"):
            verify_item_use_observations(self.root)

        broken = json.loads(json.dumps(evidence))
        broken["supportingNativeRpcCaptures"][0]["sha256"] = "not-a-hash"
        path.write_text(json.dumps(broken), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "supporting_capture_invalid"):
            verify_item_use_observations(self.root)

        broken = json.loads(json.dumps(evidence))
        del broken["observations"][0]["entityId"]
        del broken["observations"][0]["pairedProductionSamples"]["producerEntityId"]
        del broken["observations"][0]["pairedProductionSamples"]["pickTargetObjectId"]
        path.write_text(json.dumps(broken), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "operation_evidence_incomplete"):
            verify_item_use_observations(self.root)

    def test_2305_upgrade_and_factory_use_requires_paired_native_evidence(self):
        evidence_name = "item-use-observation-2026-12-26-2305.json"
        evidence_source = Path(__file__).resolve().parent.parent / evidence_name
        evidence = json.loads(evidence_source.read_text(encoding="utf-8"))
        (self.root / "item-ledger.md").write_text(
            f"| 2305 | Assembler Mk.III | 纳入 | Native use proven. [Evidence]({evidence_name}) |\n",
            encoding="utf-8",
        )
        path = self.root / evidence_name

        def write_and_verify(candidate):
            path.write_text(json.dumps(candidate), encoding="utf-8")
            return verify_item_use_observations(self.root)

        self.assertEqual({"checkedFiles": 1, "provenItemIds": [2305]}, write_and_verify(evidence))

        malformed = []
        changed = json.loads(json.dumps(evidence))
        changed["observations"][0]["sourceItemId"] = 2309
        malformed.append(changed)
        changed = json.loads(json.dumps(evidence))
        changed["observations"][0]["recipeId"] = 25
        malformed.append(changed)
        changed = json.loads(json.dumps(evidence))
        changed["observations"][0]["verifiedConnectionCount"] = 3
        malformed.append(changed)
        changed = json.loads(json.dumps(evidence))
        changed["observations"][0]["bufferStatePreserved"] = False
        malformed.append(changed)
        changed = json.loads(json.dumps(evidence))
        changed["observations"][0]["upgradeReadback"]["buffersAfter"][0]["count"] = 3
        malformed.append(changed)
        changed = json.loads(json.dumps(evidence))
        changed["observations"][0]["factoryWorkSamples"]["workingSampleCount"] = 0
        malformed.append(changed)
        changed = json.loads(json.dumps(evidence))
        changed["observations"][0]["pairedProductionSamples"]["heldOutputItemId"] = 1117
        malformed.append(changed)
        changed = json.loads(json.dumps(evidence))
        changed["observations"][0]["pairedProductionSamples"]["heldOutputObservationGameTicks"] = [150453013]
        malformed.append(changed)
        changed = json.loads(json.dumps(evidence))
        changed["observations"][0]["nativePlanetProductionWindow"]["itemId"] = 1117
        malformed.append(changed)
        changed = json.loads(json.dumps(evidence))
        changed["observations"][0]["nativePlanetProductionWindow"]["capturedAtGameTick"] -= 1
        malformed.append(changed)
        changed = json.loads(json.dumps(evidence))
        changed["observations"][0]["postSaveFactoryReadback"]["isWorking"] = False
        malformed.append(changed)
        changed = json.loads(json.dumps(evidence))
        changed["supportingNativeRpcCaptures"] = [
            {"role": capture["role"], "sha256": "A" * 64}
            for capture in changed["supportingNativeRpcCaptures"]
        ]
        malformed.append(changed)

        for candidate in malformed:
            path.write_text(json.dumps(candidate), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "operation_evidence_incomplete"):
                verify_item_use_observations(self.root)

        changed = json.loads(json.dumps(evidence))
        changed["observations"][0]["coveredByVerifiedNormalSaveGameTick"] = 150453159
        path.write_text(json.dumps(changed), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "save_coverage_invalid"):
            verify_item_use_observations(self.root)

        changed = json.loads(json.dumps(evidence))
        changed["observations"][0]["healthySameWorldReadbackGameTick"] = 150492781
        path.write_text(json.dumps(changed), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "save_coverage_invalid"):
            verify_item_use_observations(self.root)

    def test_handcraft_evidence_keeps_the_two_existing_compatible_schemas(self):
        names = ("item-use-observation-2026-12-21.json", "item-use-observation-2026-12-24.json")
        (self.root / "item-ledger.md").write_text(
            f"| 2002 | Belt | 纳入 | Used. [Evidence]({names[0]}) |\n"
            f"| 1142 | MkII | 纳入 | Used. [Evidence]({names[1]}) |\n",
            encoding="utf-8",
        )
        for name, item_id, tick in ((names[0], 2002, 100), (names[1], 1142, 200)):
            evidence = {
                "sourceSha": "a" * 40,
                "nativeVersion": "0.10.35.29659",
                "qualification": "isolated trial observation only",
                "nativeRpcCaptureSha256": "A" * 64,
                "observations": [{
                    "itemId": item_id,
                    "actionKind": "native_handcraft",
                    "terminalState": "completed",
                    "succeeded": True,
                    "originalTaskBound": True,
                    "terminalGameTick": tick,
                    "coveredByVerifiedNormalSaveGameTick": tick + 10,
                    "usageClassification": f"item_{item_id}_use_proven",
                }],
            }
            (self.root / name).write_text(json.dumps(evidence), encoding="utf-8")
        self.assertEqual({"checkedFiles": 2, "provenItemIds": [1142, 2002]},
                         verify_item_use_observations(self.root))


if __name__ == "__main__":
    unittest.main()
