import copy
import unittest

from record_catalog_snapshot import add_current_column, snapshot


class NativeCatalogSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.source = "a" * 40
        self.loaded = {"sessionId": "private", "gameLoaded": True, "ownedBySpherewright": True, "gameTick": 100,
                       "gameVersion": "0.10.35.29151"}
        self.modules = {"passed": True, "sourceSha": self.source, "processId": 1}
        self.process = {"Id": 1}
        coverage = {"declaredPrototypeCount": 1, "capturedEntryCount": 1,
                    "coverageComplete": True, "coverageIssues": []}
        self.items = {"sessionId": "private", "capturedAtGameTick": 102,
                      "items": [{"itemId": 1}], "recipes": [{"recipeId": 2}],
                      "nativeItemCoverage": copy.deepcopy(coverage), "nativeRecipeCoverage": copy.deepcopy(coverage)}
        self.progress = {"sessionId": "private", "capturedAtGameTick": 101,
                         "nativeTechnologyCatalog": {"declaredPrototypeCount": 1, "coverageComplete": True,
                             "coverageIssues": [], "entries": [{"techId": 3, "hasSaveState": True}]},
                         "technologies": [{"techId": 3, "name": "Example", "unlocked": False,
                             "currentLevel": 2, "maximumLevel": 10000, "hashUploaded": 180, "hashRequired": 360}]}
        self.manifest = {"nativeVersion": "0.10.35.29151", "items": {"ids": [1]}, "technologies": {"ids": [3]}}

    def capture(self):
        return snapshot(self.items, self.progress, self.loaded, self.modules, self.process, self.manifest, self.source)

    def test_exact_owned_cut_records_raw_levels_without_claiming_acceptance(self):
        states, proof = self.capture()
        text = ("# Ledger\n\n| 科技 ID | 原生名称 | 历史已解锁 | 历史当前／最大级 | 范围及最终证据 |\n"
                "| ---: | --- | --- | --- | --- |\n| 3 | Example | 是 | 1 / 3 | 待核实 |\n")
        updated = add_current_column(text, states, proof["technologyTick"])
        self.assertIn("| 3 | Example | 是 | 1 / 3 | 否；2 / 10000；180 / 360 hash | 待核实 |", updated)
        self.assertIn("not item use, completion or release acceptance", proof["scope"])
        self.assertNotIn("private", str(proof))
        with self.assertRaisesRegex(ValueError, "header_changed"):
            add_current_column(updated, states, 101)

    def test_mismatched_session_source_or_incomplete_native_catalog_fails_closed(self):
        for mutate, expected in (
            (lambda: self.items.update(sessionId="different"), "session_mismatch"),
            (lambda: self.modules.update(sourceSha="b" * 40), "loaded_source_unproved"),
            (lambda: self.process.update(Id=2), "loaded_source_unproved"),
            (lambda: self.loaded.update(gameVersion="0.0.0.0"), "native_version_mismatch"),
            (lambda: self.items["nativeItemCoverage"].update(coverageComplete=False), "coverage_unproved"),
            (lambda: self.progress["nativeTechnologyCatalog"]["entries"][0].update(hasSaveState=False), "coverage_unproved"),
            (lambda: self.manifest["items"].update(ids=[5]), "identities_differ"),
            (lambda: self.progress["technologies"][0].pop("hashUploaded"), "state_incomplete"),
        ):
            with self.subTest(expected=expected):
                self.setUp()
                mutate()
                with self.assertRaisesRegex(ValueError, expected): self.capture()


if __name__ == "__main__":
    unittest.main()
