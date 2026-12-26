"""Regression coverage for item-use evidence branches in verify_catalog_ledgers."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
SCENARIO_ROOT = SCRIPT_DIR.parent
PASSIVE_EVIDENCE = SCENARIO_ROOT / "item-use-observation-2026-12-26-1143.json"
PASSIVE_NAME = PASSIVE_EVIDENCE.name


def load_verifier():
    spec = importlib.util.spec_from_file_location("verify_catalog_ledgers_under_test",
                                                  SCRIPT_DIR / "verify_catalog_ledgers.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("could not load verifier module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fixture(evidence: dict, file_name: str = PASSIVE_NAME):
    owner = tempfile.TemporaryDirectory()
    root = Path(owner.name)
    label = "passive evidence" if file_name == PASSIVE_NAME else "action evidence"
    (root / "item-ledger.md").write_text(
        f"| 1143 | Mk.III proliferator | 纳入 | [{label}]({file_name}) |\n",
        encoding="utf-8")
    (root / file_name).write_text(json.dumps(evidence, ensure_ascii=False), encoding="utf-8")
    return root, owner


class VerifyCatalogLedgersItemUseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.verifier = load_verifier()
        cls.passive_template = json.loads(PASSIVE_EVIDENCE.read_text(encoding="utf-8"))

    def test_accepts_four_readback_passive_native_evidence(self):
        root, owner = fixture(self.passive_template)
        self.addCleanup(owner.cleanup)
        result = self.verifier.verify_item_use_observations(root)
        self.assertEqual([1143], result["provenItemIds"])

    def test_accepts_two_readback_passive_native_evidence(self):
        evidence = json.loads(json.dumps(self.passive_template))
        observation = evidence["observations"][0]
        observation["nativeReadbacks"] = observation["nativeReadbacks"][:2]
        observation["latestUsageGameTick"] = observation["nativeReadbacks"][-1]["capturedAtGameTick"]
        observation["normalSaveCompletedAtGameTick"] = evidence["saveCoverage"]["completedAtGameTick"]
        root, owner = fixture(evidence)
        self.addCleanup(owner.cleanup)
        result = self.verifier.verify_item_use_observations(root)
        self.assertEqual([1143], result["provenItemIds"])

    def test_rejects_passive_observation_with_action_terminal_fields(self):
        evidence = json.loads(json.dumps(self.passive_template))
        evidence["observations"][0]["originalTaskBound"] = True
        root, owner = fixture(evidence)
        self.addCleanup(owner.cleanup)
        with self.assertRaisesRegex(ValueError, "native_passive_observation_invalid"):
            self.verifier.verify_item_use_observations(root)

    def test_rejects_action_fields_inside_native_readback(self):
        evidence = json.loads(json.dumps(self.passive_template))
        evidence["observations"][0]["nativeReadbacks"][0]["terminalState"] = "completed"
        root, owner = fixture(evidence)
        self.addCleanup(owner.cleanup)
        with self.assertRaisesRegex(ValueError, "native_passive_observation_invalid"):
            self.verifier.verify_item_use_observations(root)

    def test_rejects_unordered_native_readbacks(self):
        evidence = json.loads(json.dumps(self.passive_template))
        evidence["observations"][0]["nativeReadbacks"][1], evidence["observations"][0]["nativeReadbacks"][2] = (
            evidence["observations"][0]["nativeReadbacks"][2],
            evidence["observations"][0]["nativeReadbacks"][1])
        root, owner = fixture(evidence)
        self.addCleanup(owner.cleanup)
        with self.assertRaisesRegex(ValueError, "native_passive_observation_invalid"):
            self.verifier.verify_item_use_observations(root)

    def test_rejects_uncovered_observations(self):
        evidence = json.loads(json.dumps(self.passive_template))
        evidence["saveCoverage"]["completedAtGameTick"] = 150714423
        root, owner = fixture(evidence)
        self.addCleanup(owner.cleanup)
        with self.assertRaisesRegex(ValueError, "native_passive_observation_invalid"):
            self.verifier.verify_item_use_observations(root)

    def test_rejects_nonpositive_or_mismatched_energy_drawdown(self):
        evidence = json.loads(json.dumps(self.passive_template))
        evidence["observations"][0]["positiveEnergyConsumptionJoules"] = 1
        root, owner = fixture(evidence)
        self.addCleanup(owner.cleanup)
        with self.assertRaisesRegex(ValueError, "native_passive_observation_invalid"):
            self.verifier.verify_item_use_observations(root)

    def test_rejects_unhashed_readback_source(self):
        evidence = json.loads(json.dumps(self.passive_template))
        evidence["observations"][0]["nativeReadbacks"][0]["captureSha256"] = "F" * 64
        root, owner = fixture(evidence)
        self.addCleanup(owner.cleanup)
        with self.assertRaisesRegex(ValueError, "native_passive_observation_invalid"):
            self.verifier.verify_item_use_observations(root)

    def test_rejects_replayed_or_unhealthy_save_coverage(self):
        for mutation in ("replay", "unhealthy"):
            evidence = json.loads(json.dumps(self.passive_template))
            if mutation == "replay":
                evidence["saveCoverage"]["idempotentReplay"] = True
            else:
                evidence["saveCoverage"]["readbackWriteHealth"] = "degraded"
            root, owner = fixture(evidence)
            self.addCleanup(owner.cleanup)
            with self.assertRaisesRegex(ValueError, "native_passive_observation_invalid"):
                self.verifier.verify_item_use_observations(root)

    def test_existing_action_evidence_branch_remains_accepted(self):
        file_name = "item-use-observation-action.json"
        evidence = {
            "sourceSha": "7e6b399f57b04d86df4bbfcc373917b1fea08886",
            "nativeVersion": "0.10.35.29659",
            "qualification": "synthetic action contract regression",
            "nativeRpcCaptureSha256": "A" * 64,
            "observations": [{
                "itemId": 1143,
                "actionKind": "native_handcraft",
                "terminalState": "completed",
                "succeeded": True,
                "originalTaskBound": True,
                "terminalGameTick": 10,
                "latestUsageGameTick": 10,
                "coveredByVerifiedNormalSaveGameTick": 11,
                "usageClassification": "item_1143_use_proven",
            }],
        }
        root, owner = fixture(evidence, file_name)
        self.addCleanup(owner.cleanup)
        result = self.verifier.verify_item_use_observations(root)
        self.assertEqual([1143], result["provenItemIds"])


if __name__ == "__main__":
    unittest.main()
