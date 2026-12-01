import json
from pathlib import Path
import shutil
import tempfile
import unittest

from verify_technology_observation import LATEST_OBSERVATION, summarize_level_progress, verify


ROOT = Path(__file__).resolve().parent.parent


class TechnologyObservationTests(unittest.TestCase):
    def test_native_final_level_requires_completion_and_repeat_uses_the_next_level(self):
        finite = dict(techId=2407, currentLevel=88, maximumLevel=88, hashUploaded=0, hashRequired=100, unlocked=False)
        repeat = dict(techId=2106, currentLevel=6, maximumLevel=10000, hashUploaded=0, hashRequired=100, unlocked=False)
        current = [dict(finite), dict(repeat, currentLevel=7)]
        result = summarize_level_progress([finite, repeat], current, [])
        self.assertEqual(1, result["finiteAndOneShotNativeStates"])
        self.assertEqual(0, result["finiteAndOneShotCompleted"])
        self.assertEqual(1, result["repeatStatesWithOneLevelCompleted"])
        current[0].update(unlocked=True, hashUploaded=100)
        self.assertEqual(1, summarize_level_progress([finite, repeat], current, [])["finiteAndOneShotCompleted"])

    def test_exact_id_cut_and_ledger_disagreement_are_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for name in ("technology-native-observation-2026-12-01.json", LATEST_OBSERVATION, "catalog-coverage-2026-12-01.json",
                         "catalog-identities.json", "technology-ledger.md", "item-ledger.md", "scope-native-evidence-2026-12-01.json"):
                shutil.copyfile(ROOT / name, target / name)
            report = verify(target)
            self.assertEqual(315, report["technologyIds"])
            self.assertEqual(221, report["nativeLevelProgress"]["finiteAndOneShotInScope"])
            self.assertEqual(7, report["nativeLevelProgress"]["repeatingInScopeStates"])
            scope_path = target / "scope-native-evidence-2026-12-01.json"
            scope = json.loads(scope_path.read_text(encoding="utf-8"))
            group = scope["fogProvenance20261202"]["combatExclusive"]["technologyEffectGroups"][0]
            group["ids"].append(1801)
            scope_path.write_text(json.dumps(scope, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "scope_combat_exclusion_breaks_ordinary_dependencies"):
                verify(target)
            group["ids"].pop()
            scope["fogProvenance20261202"]["excludedItemIds"].insert(2, 2317)
            scope_path.write_text(json.dumps(scope, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "scope_fog_dependencies_mismatch"):
                verify(target)
            scope["fogProvenance20261202"]["excludedItemIds"].remove(2317)
            scope["technologies"][0]["itemRequirements"][0]["requiredItemCount"] += 1
            scope_path.write_text(json.dumps(scope, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "scope_native_technology_mismatch"):
                verify(target)
            shutil.copyfile(ROOT / scope_path.name, scope_path)
            path = target / LATEST_OBSERVATION
            data = json.loads(path.read_text(encoding="utf-8"))
            data["technologies"][0]["hashUploaded"] += 1
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "ledger_mismatch"):
                verify(target)
            data["technologies"].pop()
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "identity_invalid"):
                verify(target)


if __name__ == "__main__":
    unittest.main()
