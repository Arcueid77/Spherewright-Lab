import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from verify_catalog_ledgers import rows as catalog_rows
from verify_technology_observation import (
    LATEST_OBSERVATION,
    is_supported_trial_version_pair,
    latest_observation_name,
    summarize_level_progress,
    verify,
)


ROOT = Path(__file__).resolve().parent.parent


class TechnologyObservationTests(unittest.TestCase):
    def test_10e_153_cut_covers_sorter_stacking_unlock(self):
        latest = json.loads((ROOT / "technology-native-observation-2026-12-27-153063026.json").read_text(encoding="utf-8"))
        self.assertEqual("10e688f1612abd6e914ec2ee5dc8b0973aedd5c4", latest["sourceSha"])
        self.assertEqual("0.10.35.29659", latest["nativeVersion"])
        self.assertEqual(153063026, latest["capturedAtGameTick"])
        self.assertEqual(315, latest["completeNativeTechnologyCount"])
        self.assertEqual(315, len(latest["technologies"]))
        capture_sha = "49073B8957660E6CEB2777E0A663DAB7573B758265E9755227D8FF2278C3C5F8"
        self.assertEqual(capture_sha, latest["originalCaptureSha256"])
        coverage = latest["normalSaveCoverage"]
        self.assertEqual("verified", coverage["status"])
        self.assertEqual(153063045, coverage["coveredByNormalSaveThroughGameTick"])
        self.assertEqual(153063061, coverage["healthySameWorldReadbackGameTick"])
        self.assertEqual("healthy", coverage["readbackWriteHealth"])
        self.assertEqual(capture_sha, coverage["normalSaveTerminalCaptureSha256"])
        self.assertEqual(capture_sha, coverage["healthyReadbackCaptureSha256"])
        by_id = {row["techId"]: row for row in latest["technologies"]}
        self.assertTrue(by_id[3305]["unlocked"])
        self.assertEqual(153060864, by_id[3305]["unlockTick"])
        self.assertEqual((5, 5, 900000, 900000), tuple(by_id[3305][key] for key in
                         ("currentLevel", "maximumLevel", "hashUploaded", "hashRequired")))
        self.assertEqual((2695, 360000), (by_id[1417]["hashUploaded"], by_id[1417]["hashRequired"]))
        initial = json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"]
        excluded = [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items()
                    if row[5].startswith("排除")]
        progress = summarize_level_progress(initial, latest["technologies"], excluded)
        self.assertEqual(153, progress["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(221, progress["finiteAndOneShotInScope"])
        self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])
        self.assertEqual(7, progress["repeatingInScopeStates"])

    def test_10e_154_cut_covers_3315_and_normal_save(self):
        cut = json.loads((ROOT / "technology-native-observation-2026-12-27-153800937.json").read_text(encoding="utf-8"))
        self.assertEqual("10e688f1612abd6e914ec2ee5dc8b0973aedd5c4", cut["sourceSha"])
        self.assertEqual("0.10.35.29659", cut["nativeVersion"])
        self.assertEqual(153800937, cut["capturedAtGameTick"])
        self.assertEqual(315, cut["completeNativeTechnologyCount"])
        self.assertEqual(315, len(cut["technologies"]))
        capture_sha = "B8102053B021A6D0993DB58DB4066A6F3BA3A2075021505B55A2EF04A27B3BE5"
        self.assertEqual(capture_sha, cut["originalCaptureSha256"])
        coverage = cut["normalSaveCoverage"]
        self.assertEqual("verified", coverage["status"])
        self.assertEqual(153800949, coverage["coveredByNormalSaveThroughGameTick"])
        self.assertEqual(153800960, coverage["healthySameWorldReadbackGameTick"])
        self.assertEqual("healthy", coverage["readbackWriteHealth"])
        self.assertEqual(capture_sha, coverage["normalSaveTerminalCaptureSha256"])
        self.assertEqual(capture_sha, coverage["healthyReadbackCaptureSha256"])
        by_id = {row["techId"]: row for row in cut["technologies"]}
        self.assertTrue(by_id[3315]["unlocked"])
        self.assertEqual(153794401, by_id[3315]["unlockTick"])
        self.assertEqual((5, 5, 360000, 360000), tuple(by_id[3315][key] for key in
                         ("currentLevel", "maximumLevel", "hashUploaded", "hashRequired")))
        self.assertTrue(by_id[1417]["isQueued"])
        self.assertEqual(325615, by_id[1417]["hashUploaded"])
        initial = json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"]
        excluded = [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items()
                    if row[5].startswith("排除")]
        progress = summarize_level_progress(initial, cut["technologies"], excluded)
        self.assertEqual(154, progress["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(221, progress["finiteAndOneShotInScope"])
        self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])

    def test_10e_155_cut_covers_1417_and_normal_save(self):
        cut = json.loads((ROOT / "technology-native-observation-2026-12-27-153883822.json").read_text(encoding="utf-8"))
        self.assertEqual("10e688f1612abd6e914ec2ee5dc8b0973aedd5c4", cut["sourceSha"])
        self.assertEqual("0.10.35.29659", cut["nativeVersion"])
        self.assertEqual(153883822, cut["capturedAtGameTick"])
        self.assertEqual(315, cut["completeNativeTechnologyCount"])
        self.assertEqual(315, len(cut["technologies"]))
        capture_sha = "13BC076369B9A349AF731BFB1E4479370D7D4D7B8348A72517E27D0BD6A615FF"
        self.assertEqual(capture_sha, cut["originalCaptureSha256"])
        coverage = cut["normalSaveCoverage"]
        self.assertEqual("verified", coverage["status"])
        self.assertEqual(153883833, coverage["coveredByNormalSaveThroughGameTick"])
        self.assertEqual(153883844, coverage["healthySameWorldReadbackGameTick"])
        self.assertEqual("healthy", coverage["readbackWriteHealth"])
        self.assertEqual(capture_sha, coverage["normalSaveTerminalCaptureSha256"])
        self.assertEqual(capture_sha, coverage["healthyReadbackCaptureSha256"])
        by_id = {row["techId"]: row for row in cut["technologies"]}
        self.assertTrue(by_id[1417]["unlocked"])
        self.assertEqual(153832292, by_id[1417]["unlockTick"])
        self.assertEqual((0, 0, 360000, 360000), tuple(by_id[1417][key] for key in
                         ("currentLevel", "maximumLevel", "hashUploaded", "hashRequired")))
        self.assertEqual(135342, by_id[1505]["hashUploaded"])
        self.assertTrue(by_id[1505]["isQueued"])
        initial = json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"]
        excluded = [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items()
                    if row[5].startswith("排除")]
        progress = summarize_level_progress(initial, cut["technologies"], excluded)
        self.assertEqual(155, progress["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(221, progress["finiteAndOneShotInScope"])
        self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])

    def test_10e_156_cut_covers_3306_and_normal_save(self):
        cut = json.loads((ROOT / "technology-native-observation-2026-12-27-154591750.json").read_text(encoding="utf-8"))
        self.assertEqual("10e688f1612abd6e914ec2ee5dc8b0973aedd5c4", cut["sourceSha"])
        self.assertEqual("0.10.35.29659", cut["nativeVersion"])
        self.assertEqual(154591750, cut["capturedAtGameTick"])
        self.assertEqual(315, cut["completeNativeTechnologyCount"])
        self.assertEqual(315, len(cut["technologies"]))
        capture_sha = "BE278CC27C4B73AAD34B7523CC9B2EA34EACE6F772C5F9AE44F9047E686F6005"
        self.assertEqual(capture_sha, cut["originalCaptureSha256"])
        coverage = cut["normalSaveCoverage"]
        self.assertEqual("verified", coverage["status"])
        self.assertEqual(154591763, coverage["coveredByNormalSaveThroughGameTick"])
        self.assertEqual(154591774, coverage["healthySameWorldReadbackGameTick"])
        self.assertEqual("healthy", coverage["readbackWriteHealth"])
        self.assertEqual(capture_sha, coverage["normalSaveTerminalCaptureSha256"])
        self.assertEqual(capture_sha, coverage["healthyReadbackCaptureSha256"])
        by_id = {row["techId"]: row for row in cut["technologies"]}
        self.assertTrue(by_id[3306]["unlocked"])
        self.assertEqual(154574813, by_id[3306]["unlockTick"])
        self.assertEqual((1, 1, 1080000, 1080000), tuple(by_id[3306][key] for key in
                         ("currentLevel", "maximumLevel", "hashUploaded", "hashRequired")))
        self.assertTrue(by_id[3705]["isQueued"])
        self.assertEqual(18897, by_id[3705]["hashUploaded"])
        initial = json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"]
        excluded = [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items()
                    if row[5].startswith("排除")]
        progress = summarize_level_progress(initial, cut["technologies"], excluded)
        self.assertEqual(156, progress["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(221, progress["finiteAndOneShotInScope"])
        self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])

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

    def test_trial_version_pair_is_exact_and_source_bound(self):
        self.assertTrue(is_supported_trial_version_pair(
            "0.10.35.29151", "0.10.35.29659", "960c69fb3795722a74a426a354d5d28165db78a4"))
        self.assertTrue(is_supported_trial_version_pair(
            "0.10.35.29151", "0.10.35.29659", "7e6b399f57b04d86df4bbfcc373917b1fea08886"))
        self.assertTrue(is_supported_trial_version_pair(
            "0.10.35.29151", "0.10.35.29659", "a03179584de47fae92b5a75e04bc20bf60319485"))
        self.assertTrue(is_supported_trial_version_pair(
            "0.10.35.29151", "0.10.35.29659", "10e688f1612abd6e914ec2ee5dc8b0973aedd5c4"))
        self.assertFalse(is_supported_trial_version_pair(
            "0.10.35.29151", "0.10.35.29659", "41f5cfc0904f7af3dca85069299e3dd7ddd3663c"))
        self.assertFalse(is_supported_trial_version_pair(
            "0.10.35.29151", "0.10.35.29660", "7e6b399f57b04d86df4bbfcc373917b1fea08886"))
        self.assertFalse(is_supported_trial_version_pair(
            "0.10.35.29151", "0.10.35.29659", "10e688f1612abd6e914ec2ee5dc8b0973aedd5c5"))
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for name in ("technology-native-observation-2026-12-01.json", LATEST_OBSERVATION,
                         "catalog-coverage-2026-12-01.json", "catalog-identities.json", "technology-ledger.md",
                         "item-ledger.md", "scope-native-evidence-2026-12-01.json"):
                shutil.copyfile(ROOT / name, target / name)
            path = target / LATEST_OBSERVATION
            latest = json.loads(path.read_text(encoding="utf-8"))
            latest["nativeVersion"] = "0.10.35.29660"
            path.write_text(json.dumps(latest, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "technology_observation_identity_invalid"):
                verify(target)
            latest["nativeVersion"] = "0.10.35.29659"
            latest["sourceSha"] = "41f5cfc0904f7af3dca85069299e3dd7ddd3663c"
            path.write_text(json.dumps(latest, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "technology_observation_identity_invalid"):
                verify(target)
            latest["sourceSha"] = "0" * 40
            path.write_text(json.dumps(latest, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "technology_observation_identity_invalid"):
                verify(target)

    def test_same_native_version_historical_cut_still_validates(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for name in ("technology-native-observation-2026-12-01.json", LATEST_OBSERVATION,
                         "catalog-coverage-2026-12-01.json", "catalog-identities.json", "technology-ledger.md",
                         "item-ledger.md", "scope-native-evidence-2026-12-01.json"):
                shutil.copyfile(ROOT / name, target / name)
            historical = json.loads((ROOT / "technology-native-observation-2026-12-04-range3.json").read_text(encoding="utf-8"))
            latest_path = target / LATEST_OBSERVATION
            latest_path.write_text(json.dumps(historical, ensure_ascii=False), encoding="utf-8")
            ledger_path = target / "technology-ledger.md"
            lines = ledger_path.read_text(encoding="utf-8").splitlines(keepends=True)
            by_id = {row["techId"]: row for row in historical["technologies"]}
            for index, line in enumerate(lines):
                if not line.startswith("| "):
                    continue
                parts = line.split("|")
                try:
                    tech_id = int(parts[1].strip())
                except (IndexError, ValueError):
                    continue
                row = by_id.get(tech_id)
                if row is None:
                    continue
                state = (f"{'是' if row['unlocked'] else '否'}；{row['currentLevel']} / {row['maximumLevel']}；"
                         f"{row['hashUploaded']} / {row['hashRequired']} hash")
                parts[5] = " " + state + " "
                lines[index] = "|".join(parts)
            ledger_path.write_text("".join(lines), encoding="utf-8")
            report = verify(target)
            self.assertEqual("0.10.35.29151", report["latestObservation"]["nativeVersion"])

    def test_private_mcp_jsonl_can_recheck_the_exact_latest_cut(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for name in ("technology-native-observation-2026-12-01.json", LATEST_OBSERVATION,
                         "catalog-coverage-2026-12-01.json", "catalog-identities.json", "technology-ledger.md",
                         "item-ledger.md", "scope-native-evidence-2026-12-01.json"):
                shutil.copyfile(ROOT / name, target / name)
            latest_path = target / LATEST_OBSERVATION
            latest = json.loads(latest_path.read_text(encoding="utf-8"))
            capture = {
                "capturedAtGameTick": latest["capturedAtGameTick"],
                "nativeTechnologyCatalog": {
                    "coverageComplete": True, "coverageIssues": [],
                    "declaredPrototypeCount": len(latest["technologies"]),
                    "entries": [{"techId": row["techId"], "hasSaveState": True}
                                for row in latest["technologies"]],
                },
                "technologies": latest["technologies"],
            }
            record = {
                "request": {"method": "tools/call", "params": {"name": "spherewright_get_progression_state"}},
                "response": {"result": {"structuredContent": {"success": True, "result": capture}}},
            }
            later_capture = json.loads(json.dumps(capture, ensure_ascii=False))
            later_capture["capturedAtGameTick"] += 1
            later_capture["technologies"][0]["hashUploaded"] += 1
            later_record = {
                "request": {"method": "tools/call", "params": {"name": "spherewright_get_progression_state"}},
                "response": {"result": {"structuredContent": {"success": True, "result": later_capture}}},
            }
            raw = (json.dumps(record, ensure_ascii=False) + "\n"
                   + json.dumps(later_record, ensure_ascii=False) + "\n").encode("utf-8")
            raw_path = target / "private-progression-rpc.jsonl"
            raw_path.write_bytes(raw)
            latest["originalCaptureSha256"] = hashlib.sha256(raw).hexdigest().upper()
            latest_path.write_text(json.dumps(latest, ensure_ascii=False), encoding="utf-8")
            report = verify(target, latest_raw_path=raw_path)
            self.assertTrue(report["latestObservation"]["rawCaptureRechecked"])

    def test_latest_file_is_selected_by_capture_tick(self):
        candidates = [
            (json.loads(path.read_text(encoding="utf-8"))["capturedAtGameTick"], path.name)
            for path in ROOT.glob("technology-native-observation-*.json")
        ]
        highest_tick = max(tick for tick, _ in candidates)
        self.assertEqual(1, sum(tick == highest_tick for tick, _ in candidates))
        self.assertEqual(LATEST_OBSERVATION, latest_observation_name(ROOT))
        self.assertIn((highest_tick, LATEST_OBSERVATION), candidates)

    def test_a031_146_and_147_cuts_keep_distinct_sources_and_save_boundaries(self):
        preceding = json.loads((ROOT / "technology-native-observation-2026-12-26-151058461.json").read_text(encoding="utf-8"))
        current = json.loads((ROOT / "technology-native-observation-2026-12-26-151081152.json").read_text(encoding="utf-8"))
        self.assertEqual("7e6b399f57b04d86df4bbfcc373917b1fea08886", preceding["sourceSha"])
        self.assertEqual("a03179584de47fae92b5a75e04bc20bf60319485", current["sourceSha"])
        self.assertEqual(151058461, preceding["capturedAtGameTick"])
        self.assertEqual(151081152, current["capturedAtGameTick"])
        for cut, saved, readback in ((preceding, 151058474, 151058486), (current, 151081165, 151081177)):
            self.assertEqual(315, cut["completeNativeTechnologyCount"])
            self.assertEqual(315, len(cut["technologies"]))
            coverage = cut["normalSaveCoverage"]
            self.assertEqual("verified", coverage["status"])
            self.assertEqual(saved, coverage["coveredByNormalSaveThroughGameTick"])
            self.assertEqual(readback, coverage["healthySameWorldReadbackGameTick"])
            self.assertEqual(cut["originalCaptureSha256"], coverage["normalSaveTerminalCaptureSha256"])
        before = {row["techId"]: row for row in preceding["technologies"]}
        after = {row["techId"]: row for row in current["technologies"]}
        self.assertEqual(216000, before[6003]["hashUploaded"])
        self.assertEqual(205582, before[2503]["hashUploaded"])
        self.assertTrue(after[2503]["unlocked"])
        self.assertEqual(151072514, after[2503]["unlockTick"])
        self.assertEqual(9772, after[3313]["hashUploaded"])

    def test_a031_148_and_149_cuts_share_the_later_save_boundary(self):
        preceding = json.loads((ROOT / "technology-native-observation-2026-12-26-151471959.json").read_text(encoding="utf-8"))
        saved = json.loads((ROOT / "technology-native-observation-2026-12-26-151547742.json").read_text(encoding="utf-8"))
        self.assertEqual("a03179584de47fae92b5a75e04bc20bf60319485", preceding["sourceSha"])
        self.assertEqual("a03179584de47fae92b5a75e04bc20bf60319485", saved["sourceSha"])
        self.assertEqual(151471959, preceding["capturedAtGameTick"])
        self.assertEqual(151547742, saved["capturedAtGameTick"])
        for cut in (preceding, saved):
            self.assertEqual(315, cut["completeNativeTechnologyCount"])
            self.assertEqual(315, len(cut["technologies"]))
            coverage = cut["normalSaveCoverage"]
            self.assertEqual("verified", coverage["status"])
            self.assertEqual(151553969, coverage["coveredByNormalSaveThroughGameTick"])
            self.assertEqual(151553988, coverage["healthySameWorldReadbackGameTick"])
            self.assertEqual("healthy", coverage["readbackWriteHealth"])
            self.assertRegex(cut["originalCaptureSha256"], r"[0-9A-F]{64}")
            self.assertEqual("15092EACB7578CDCA3DF850B46B6AE32618F94A676185BB4AD723D3AD87D9EE6",
                             coverage["normalSaveTerminalCaptureSha256"])
        before = {row["techId"]: row for row in preceding["technologies"]}
        after = {row["techId"]: row for row in saved["technologies"]}
        initial = json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"]
        excluded = [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items()
                    if row[5].startswith("排除")]
        self.assertEqual(148, summarize_level_progress(
            initial, preceding["technologies"], excluded)["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(149, summarize_level_progress(
            initial, saved["technologies"], excluded)["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(212916, before[1804]["hashUploaded"])
        self.assertEqual(120000, before[3313]["hashUploaded"])
        self.assertTrue(after[1804]["unlocked"])
        self.assertEqual(151473947, after[1804]["unlockTick"])
        self.assertEqual(216000, after[1804]["hashUploaded"])
        self.assertEqual(120000, after[3313]["hashUploaded"])

    def test_10e_149_cut_is_bound_to_its_own_save_and_exact_source(self):
        cut = json.loads((ROOT / "technology-native-observation-2026-12-26-151673719.json").read_text(encoding="utf-8"))
        self.assertEqual("10e688f1612abd6e914ec2ee5dc8b0973aedd5c4", cut["sourceSha"])
        self.assertTrue(is_supported_trial_version_pair(
            "0.10.35.29151", cut["nativeVersion"], cut["sourceSha"]))
        self.assertEqual(151673719, cut["capturedAtGameTick"])
        self.assertEqual(315, cut["completeNativeTechnologyCount"])
        self.assertEqual(315, len(cut["technologies"]))
        coverage = cut["normalSaveCoverage"]
        self.assertEqual("verified", coverage["status"])
        self.assertEqual(151673732, coverage["coveredByNormalSaveThroughGameTick"])
        self.assertEqual(151673743, coverage["healthySameWorldReadbackGameTick"])
        self.assertEqual("healthy", coverage["readbackWriteHealth"])
        self.assertEqual("55752971D2E34A0BFB022F82856CE99050E12263A5E2C800B86DAFBAF9BB395A",
                         coverage["normalSaveTerminalCaptureSha256"])
        by_id = {row["techId"]: row for row in cut["technologies"]}
        self.assertEqual(120000, by_id[3313]["hashUploaded"])
        self.assertEqual(216000, by_id[1804]["hashUploaded"])
        self.assertEqual(120892, by_id[2953]["hashUploaded"])

    def test_10e_150_cut_is_bound_to_its_own_save_and_exact_source(self):
        cut = json.loads((ROOT / "technology-native-observation-2026-12-26-151914412.json").read_text(encoding="utf-8"))
        self.assertEqual("10e688f1612abd6e914ec2ee5dc8b0973aedd5c4", cut["sourceSha"])
        self.assertTrue(is_supported_trial_version_pair(
            "0.10.35.29151", cut["nativeVersion"], cut["sourceSha"]))
        self.assertEqual("0.10.35.29659", cut["nativeVersion"])
        self.assertEqual(151914412, cut["capturedAtGameTick"])
        self.assertEqual(315, cut["completeNativeTechnologyCount"])
        self.assertEqual(315, len(cut["technologies"]))
        coverage = cut["normalSaveCoverage"]
        self.assertEqual("verified", coverage["status"])
        self.assertEqual(151914461, coverage["lastConfirmedNormalSaveGameTick"])
        self.assertEqual(151914461, coverage["coveredByNormalSaveThroughGameTick"])
        self.assertEqual(151914472, coverage["healthySameWorldReadbackGameTick"])
        self.assertEqual("healthy", coverage["readbackWriteHealth"])
        self.assertRegex(cut["originalCaptureSha256"], r"[0-9A-F]{64}")
        self.assertEqual(cut["originalCaptureSha256"], coverage["normalSaveTerminalCaptureSha256"])
        self.assertEqual(cut["originalCaptureSha256"], coverage["healthyReadbackCaptureSha256"])
        by_id = {row["techId"]: row for row in cut["technologies"]}
        self.assertEqual(144000, by_id[2953]["hashUploaded"])
        self.assertEqual(144000, by_id[2953]["hashRequired"])
        self.assertEqual(165095, by_id[3704]["hashUploaded"])
        self.assertEqual(114616, by_id[1505]["hashUploaded"])
        self.assertEqual(5205, by_id[1523]["hashUploaded"])
        first = json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"]
        excluded = [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items()
                    if row[5].startswith("排除")]
        progress = summarize_level_progress(first, cut["technologies"], excluded)
        self.assertEqual(150, progress["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])

    def test_latest_cut_is_complete_and_normal_save_coverage_is_explicit(self):
        latest = json.loads((ROOT / LATEST_OBSERVATION).read_text(encoding="utf-8"))
        self.assertEqual("10e688f1612abd6e914ec2ee5dc8b0973aedd5c4", latest["sourceSha"])
        self.assertEqual("0.10.35.29659", latest["nativeVersion"])
        latest_captured_tick = max(
            json.loads(path.read_text(encoding="utf-8"))["capturedAtGameTick"]
            for path in ROOT.glob("technology-native-observation-*.json"))
        self.assertEqual(latest_captured_tick, latest["capturedAtGameTick"])
        self.assertEqual(315, latest["completeNativeTechnologyCount"])
        self.assertEqual(315, len(latest["technologies"]))
        coverage = latest["normalSaveCoverage"]
        self.assertEqual("verified", coverage["status"])
        self.assertGreaterEqual(coverage["coveredByNormalSaveThroughGameTick"], latest["capturedAtGameTick"])
        self.assertEqual(coverage["lastConfirmedNormalSaveGameTick"], coverage["coveredByNormalSaveThroughGameTick"])
        self.assertGreaterEqual(coverage["healthySameWorldReadbackGameTick"], coverage["coveredByNormalSaveThroughGameTick"])
        self.assertEqual("healthy", coverage["readbackWriteHealth"])
        self.assertTrue(coverage["normalSaveTerminalCaptureSha256"])
        self.assertTrue(coverage["healthyReadbackCaptureSha256"])
        report = verify(ROOT)
        self.assertEqual("verified", report["latestObservation"]["normalSaveCoverageStatus"])
        self.assertEqual(latest["capturedAtGameTick"], report["latestObservation"]["capturedAtGameTick"])
        self.assertEqual(coverage["lastConfirmedNormalSaveGameTick"],
                         report["latestObservation"]["lastConfirmedNormalSaveGameTick"])
        first = json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"]
        excluded = [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items()
                    if row[5].startswith("排除")]
        self.assertEqual(summarize_level_progress(first, latest["technologies"], excluded),
                         report["nativeLevelProgress"])

    def test_regular_newer_cut_is_selected_without_changing_latest_tick_assertions(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for name in ("technology-native-observation-2026-12-01.json", LATEST_OBSERVATION,
                         "catalog-coverage-2026-12-01.json", "catalog-identities.json", "technology-ledger.md",
                         "item-ledger.md", "scope-native-evidence-2026-12-01.json"):
                shutil.copyfile(ROOT / name, target / name)
            latest = json.loads((target / LATEST_OBSERVATION).read_text(encoding="utf-8"))
            new_tick = latest["capturedAtGameTick"] + 17
            latest["capturedAtGameTick"] = new_tick
            latest["originalCaptureSha256"] = "C" * 64
            latest["normalSaveCoverage"] = {
                "status": "verified",
                "lastConfirmedNormalSaveGameTick": new_tick + 1,
                "coveredByNormalSaveThroughGameTick": new_tick + 1,
                "healthySameWorldReadbackGameTick": new_tick + 2,
                "readbackWriteHealth": "healthy",
                "normalSaveTerminalCaptureSha256": "A" * 64,
                "healthyReadbackCaptureSha256": "B" * 64,
                "note": "synthetic same-source later cut",
            }
            new_name = f"technology-native-observation-synthetic-{new_tick}.json"
            (target / new_name).write_text(json.dumps(latest, ensure_ascii=False), encoding="utf-8")
            report = verify(target)
            self.assertEqual(new_name, latest_observation_name(target))
            self.assertEqual(new_tick, report["latestObservation"]["capturedAtGameTick"])
            self.assertEqual(315, report["technologyIds"])
            self.assertEqual("verified", report["latestObservation"]["normalSaveCoverageStatus"])

    def test_latest_pending_save_coverage_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            for name in ("technology-native-observation-2026-12-01.json", LATEST_OBSERVATION,
                         "catalog-coverage-2026-12-01.json", "catalog-identities.json", "technology-ledger.md",
                         "item-ledger.md", "scope-native-evidence-2026-12-01.json"):
                shutil.copyfile(ROOT / name, target / name)
            path = target / LATEST_OBSERVATION
            latest = json.loads(path.read_text(encoding="utf-8"))
            capture_tick = latest["capturedAtGameTick"]
            preceding_tick = capture_tick - 1
            del latest["normalSaveCoverage"]
            path.write_text(json.dumps(latest, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "save_coverage_missing"):
                verify(target)
            latest["normalSaveCoverage"] = {
                "status": "pending", "lastConfirmedNormalSaveGameTick": preceding_tick,
                "coveredByNormalSaveThroughGameTick": None, "laterAutoSave0GameTick": None,
                "note": "not covered",
            }
            path.write_text(json.dumps(latest, ensure_ascii=False), encoding="utf-8")
            self.assertEqual("pending", verify(target)["latestObservation"]["normalSaveCoverageStatus"])
            latest["normalSaveCoverage"]["laterAutoSave0GameTick"] = preceding_tick
            path.write_text(json.dumps(latest, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "pending_save_coverage_invalid"):
                verify(target)
            latest["normalSaveCoverage"] = {
                "status": "verified", "lastConfirmedNormalSaveGameTick": preceding_tick,
                "coveredByNormalSaveThroughGameTick": preceding_tick,
                "healthySameWorldReadbackGameTick": capture_tick,
                "readbackWriteHealth": "blocked",
                "normalSaveTerminalCaptureSha256": "A" * 64,
                "healthyReadbackCaptureSha256": "B" * 64,
                "note": "bad readback",
            }
            path.write_text(json.dumps(latest, ensure_ascii=False), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "verified_save_coverage_invalid"):
                verify(target)

    def test_preceding_7e6_cut_keeps_its_saved_boundary(self):
        cut = json.loads((ROOT / "technology-native-observation-2026-12-26-150099770.json").read_text(encoding="utf-8"))
        self.assertEqual(150099770, cut["capturedAtGameTick"])
        self.assertIn("150114002", cut["scope"])

    def test_143_preceding_cut_is_covered_by_later_normal_save(self):
        cut = json.loads((ROOT / "technology-native-observation-2026-12-26-150221506.json").read_text(encoding="utf-8"))
        self.assertEqual(150221506, cut["capturedAtGameTick"])
        self.assertEqual("verified", cut["normalSaveCoverage"]["status"])
        self.assertEqual(150246773, cut["normalSaveCoverage"]["coveredByNormalSaveThroughGameTick"])
        self.assertEqual("healthy", cut["normalSaveCoverage"]["readbackWriteHealth"])

    def test_960c_142_cut_is_preserved_with_its_own_saved_boundary(self):
        cut = json.loads((ROOT / "technology-native-observation-2026-12-26-149917407.json").read_text(encoding="utf-8"))
        self.assertEqual(149917407, cut["capturedAtGameTick"])
        self.assertEqual(315, cut["completeNativeTechnologyCount"])
        self.assertEqual("960c69fb3795722a74a426a354d5d28165db78a4", cut["sourceSha"])
        self.assertIn("149924634", cut["scope"])
        by_id = {row["techId"]: row for row in cut["technologies"]}
        self.assertTrue(by_id[1305]["unlocked"])
        self.assertEqual(149916251, by_id[1305]["unlockTick"])
        self.assertEqual(102406, by_id[1505]["hashUploaded"])
        self.assertEqual(360000, by_id[1505]["hashRequired"])
        first = json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"]
        excluded = [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items()
                    if row[5].startswith("排除")]
        progress = summarize_level_progress(first, cut["technologies"], excluded)
        self.assertEqual(142, progress["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])

    def test_140_cut_has_its_own_saved_boundary_and_exact_queue_progress(self):
        cut = json.loads((ROOT / "technology-native-observation-2026-12-26-149213936.json").read_text(encoding="utf-8"))
        self.assertEqual(149213936, cut["capturedAtGameTick"])
        self.assertEqual(315, cut["completeNativeTechnologyCount"])
        self.assertEqual("960c69fb3795722a74a426a354d5d28165db78a4", cut["sourceSha"])
        self.assertIn("149344442", cut["scope"])
        by_id = {row["techId"]: row for row in cut["technologies"]}
        self.assertTrue(by_id[3203]["unlocked"])
        self.assertEqual(149190667, by_id[3203]["unlockTick"])
        self.assertTrue(by_id[3304]["isQueued"])
        self.assertEqual(19852, by_id[3304]["hashUploaded"])
        self.assertEqual(174, by_id[1305]["hashUploaded"])
        first = json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"]
        excluded = [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items()
                    if row[5].startswith("排除")]
        progress = summarize_level_progress(first, cut["technologies"], excluded)
        self.assertEqual(140, progress["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])

    def test_historical_138_cut_and_139_save_remain_preserved(self):
        preceding = json.loads((ROOT / "technology-native-observation-2026-12-26-148995622.json").read_text(encoding="utf-8"))
        saved = json.loads((ROOT / "technology-native-observation-2026-12-26-149067839.json").read_text(encoding="utf-8"))
        self.assertEqual(148995622, preceding["capturedAtGameTick"])
        self.assertEqual(315, preceding["completeNativeTechnologyCount"])
        self.assertIn("149072985", preceding["scope"])
        self.assertIn("149072985", saved["scope"])
        by_id = {row["techId"]: row for row in preceding["technologies"]}
        self.assertTrue(by_id[3902]["unlocked"])
        self.assertEqual(148990832, by_id[3902]["unlockTick"])
        self.assertEqual(120160, by_id[4103]["hashUploaded"])
        self.assertNotIn("Normal Save completed at 148995622", preceding["scope"])
        progress = summarize_level_progress(
            json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"],
            preceding["technologies"],
            [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items() if row[5].startswith("排除")],
        )
        self.assertEqual(138, progress["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])

    def test_preceding_137_cut_remains_saved_and_preserved(self):
        preceding = json.loads((ROOT / "technology-native-observation-2026-12-26-148833522.json").read_text(encoding="utf-8"))
        self.assertEqual(148833522, preceding["capturedAtGameTick"])
        self.assertIn("148838835", preceding["scope"])
        by_id = {row["techId"]: row for row in preceding["technologies"]}
        self.assertTrue(by_id[2305]["unlocked"])
        self.assertEqual(148829799, by_id[2305]["unlockTick"])
        self.assertEqual(257013, by_id[3902]["hashUploaded"])
        progress = summarize_level_progress(
            json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"],
            preceding["technologies"],
            [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items() if row[5].startswith("排除")],
        )
        self.assertEqual(137, progress["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])

    def test_preceding_136_cut_is_saved_and_preserved(self):
        preceding = json.loads((ROOT / "technology-native-observation-2026-12-26-148543051.json").read_text(encoding="utf-8"))
        self.assertEqual(148543051, preceding["capturedAtGameTick"])
        self.assertEqual(315, preceding["completeNativeTechnologyCount"])
        self.assertIn("148547965", preceding["scope"])
        by_id = {row["techId"]: row for row in preceding["technologies"]}
        self.assertTrue(by_id[3504]["unlocked"])
        self.assertEqual(148541949, by_id[3504]["unlockTick"])
        self.assertEqual(993, by_id[2305]["hashUploaded"])
        progress = summarize_level_progress(
            json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"],
            preceding["technologies"],
            [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items() if row[5].startswith("排除")],
        )
        self.assertEqual(136, progress["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])

    def test_preceding_135_cut_remains_saved_and_preserved(self):
        preceding = json.loads((ROOT / "technology-native-observation-2026-12-25-148089407.json").read_text(encoding="utf-8"))
        self.assertEqual(148089407, preceding["capturedAtGameTick"])
        self.assertEqual(315, preceding["completeNativeTechnologyCount"])
        self.assertIn("148092106", preceding["scope"])
        by_id = {row["techId"]: row for row in preceding["technologies"]}
        self.assertTrue(by_id[3602]["unlocked"])
        self.assertEqual(148080271, by_id[3602]["unlockTick"])
        self.assertEqual(5856, by_id[3504]["hashUploaded"])
        progress = summarize_level_progress(
            json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"],
            preceding["technologies"],
            [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items() if row[5].startswith("排除")],
        )
        self.assertEqual(135, progress["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])

    def test_preceding_134_cut_is_saved_and_preserved(self):
        preceding = json.loads((ROOT / "technology-native-observation-2026-12-25-147503661.json").read_text(encoding="utf-8"))
        self.assertEqual(147503661, preceding["capturedAtGameTick"])
        self.assertEqual(315, preceding["completeNativeTechnologyCount"])
        self.assertIn("147553876", preceding["scope"])
        by_id = {row["techId"]: row for row in preceding["technologies"]}
        self.assertTrue(by_id[1712]["unlocked"])
        self.assertEqual(147466530, by_id[1712]["unlockTick"])
        progress = summarize_level_progress(
            json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"],
            preceding["technologies"],
            [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items() if row[5].startswith("排除")],
        )
        self.assertEqual(134, progress["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])

    def test_preceding_132_cut_is_saved_and_preserved(self):
        preceding = json.loads((ROOT / "technology-native-observation-2026-12-25-146639933.json").read_text(encoding="utf-8"))
        self.assertEqual(146639933, preceding["capturedAtGameTick"])
        self.assertEqual(315, preceding["completeNativeTechnologyCount"])
        self.assertIn("146645537", preceding["scope"])
        by_id = {row["techId"]: row for row in preceding["technologies"]}
        self.assertTrue(by_id[3103]["unlocked"])
        self.assertEqual(146622877, by_id[3103]["unlockTick"])
        progress = summarize_level_progress(
            json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"],
            preceding["technologies"],
            [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items() if row[5].startswith("排除")],
        )
        self.assertEqual(132, progress["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])

    def test_preceding_130_cut_remains_covered_and_preserved(self):
        previous = json.loads((ROOT / "technology-native-observation-2026-12-25-145963905.json").read_text(encoding="utf-8"))
        self.assertEqual(145963905, previous["capturedAtGameTick"])
        self.assertIn("145964384", previous["scope"])
        self.assertEqual(315, previous["completeNativeTechnologyCount"])
        progress = summarize_level_progress(
            json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"],
            previous["technologies"],
            [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items() if row[5].startswith("排除")],
        )
        self.assertEqual(130, progress["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])


    def test_10e_151_and_152_cuts_keep_exact_native_and_save_boundaries(self):
        preceding = json.loads((ROOT / "technology-native-observation-2026-12-26-152133809.json").read_text(encoding="utf-8"))
        latest = json.loads((ROOT / "technology-native-observation-2026-12-27-152543675.json").read_text(encoding="utf-8"))
        expected = (
            (preceding, 152133809, 152133822, 152133833,
             "37060C8AC16A7C868DC43C72BDD9A6697B82CDD30D18AED81DBB8CE2F6E55E9F"),
            (latest, 152543675, 152543688, 152543699,
             "2B12A1D178F1A7A8185CF3C95EE53C72A66F1E416CAC87F82690BC5D5145E4A9"),
        )
        initial = json.loads((ROOT / "technology-native-observation-2026-12-01.json").read_text(encoding="utf-8"))["technologies"]
        excluded = [tech_id for tech_id, row in catalog_rows(ROOT / "technology-ledger.md").items()
                    if row[5].startswith("排除")]
        for cut, tick, save_tick, readback_tick, capture_sha in expected:
            self.assertEqual("10e688f1612abd6e914ec2ee5dc8b0973aedd5c4", cut["sourceSha"])
            self.assertEqual("0.10.35.29659", cut["nativeVersion"])
            self.assertEqual(tick, cut["capturedAtGameTick"])
            self.assertEqual(315, cut["completeNativeTechnologyCount"])
            self.assertEqual(315, len(cut["technologies"]))
            self.assertEqual(capture_sha, cut["originalCaptureSha256"])
            coverage = cut["normalSaveCoverage"]
            self.assertEqual("verified", coverage["status"])
            self.assertEqual(save_tick, coverage["coveredByNormalSaveThroughGameTick"])
            self.assertEqual(readback_tick, coverage["healthySameWorldReadbackGameTick"])
            self.assertEqual("healthy", coverage["readbackWriteHealth"])
            self.assertEqual(capture_sha, coverage["normalSaveTerminalCaptureSha256"])
            self.assertEqual(capture_sha, coverage["healthyReadbackCaptureSha256"])
            progress = summarize_level_progress(initial, cut["technologies"], excluded)
            self.assertEqual(0, progress["repeatStatesInScopeWithOneLevelCompleted"])
        first = {row["techId"]: row for row in preceding["technologies"]}
        latest_rows = {row["techId"]: row for row in latest["technologies"]}
        self.assertEqual(151, summarize_level_progress(initial, preceding["technologies"], excluded)["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(152, summarize_level_progress(initial, latest["technologies"], excluded)["finiteAndOneShotInScopeCompleted"])
        self.assertEqual(152076880, first[3704]["unlockTick"])
        self.assertEqual(300000, first[3704]["hashUploaded"])
        self.assertFalse(first[3314]["unlocked"])
        self.assertEqual(38248, first[3314]["hashUploaded"])
        self.assertTrue(latest_rows[3314]["unlocked"])
        self.assertEqual(152526065, latest_rows[3314]["unlockTick"])
        self.assertEqual(288000, latest_rows[3314]["hashUploaded"])


if __name__ == "__main__":
    unittest.main()
