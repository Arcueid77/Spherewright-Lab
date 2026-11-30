import copy
import unittest

from latest_save_policy import latest_source_matches, opened_latest, research_candidate


class LatestSavePolicyTests(unittest.TestCase):
    def setUp(self):
        self.primary = {"gameTick": 100, "sha256": "A", "nativeWorldIdentitySha256": "1" * 64}
        self.last = {"gameTick": 120, "sha256": "B", "nativeWorldIdentitySha256": "1" * 64}
        self.old = {"complete": True, "verified": True, "latest": {"primary": {"gameTick": 100, "sha256": "A"}}}
        self.current = {"complete": True, "verified": True, "latest": {
            "primary": {"gameTick": 100, "sha256": "A"}, "lastExit": {"gameTick": 120, "sha256": "B"}}}

    def test_newer_fixed_save_requires_matching_creation_and_both_backups(self):
        self.assertTrue(latest_source_matches(self.primary, self.last, self.old, self.current, 120))
        for field, value in (("nativeWorldIdentitySha256", "2" * 64), ("gameTick", 99), ("sha256", "C")):
            changed = dict(self.last, **{field: value})
            self.assertFalse(latest_source_matches(self.primary, changed, self.old, self.current, 120))
        self.assertFalse(latest_source_matches(self.primary, self.last, self.old, {"verified": False}, 120))

    def test_open_is_not_healthy_automation_or_an_older_world(self):
        result = {"actionKind": "resume-owned-game", "terminal": True, "succeeded": True,
                  "state": "completed", "actionId": "original"}
        session = {"gameLoaded": True, "ownedBySpherewright": True, "writesAllowed": False,
                   "writeHealth": "quarantined", "writeQuarantineActionId": "original",
                   "peacefulMode": "confirmed_peaceful", "sandboxMode": "confirmed_disabled",
                   "gameTick": 120, "localPlanetId": 104, "sessionId": "owned"}
        self.assertTrue(opened_latest(result, session, 120))
        for field, value in (("gameTick", 100), ("writesAllowed", True), ("writeQuarantineActionId", "other")):
            self.assertFalse(opened_latest(result, dict(session, **{field: value}), 120))

    def test_only_complete_bounded_stress_research_is_selected(self):
        state = {"selectionStateHash": "fresh", "techQueue": [], "currentTechId": 0, "technologies": [
            {"techId": 1522, "unlocked": True},
            {"techId": 1523, "unlocked": False, "isQueued": False, "prerequisiteTechIds": [1522],
             "itemRequirements": [{"itemId": i, "requiredItemCount": 3000, "pointsPerHash": 20, "isMatrix": True}
                                  for i in range(6001, 6006)]}]}
        selected = research_candidate(state, 6000)
        self.assertEqual(1523, selected[0])
        self.assertEqual(5, len(selected[1]))
        for mutation in ("queued", "missing_requirement", "locked_prerequisite", "over_budget"):
            changed = copy.deepcopy(state)
            if mutation == "queued": changed["techQueue"] = [1523]
            if mutation == "missing_requirement": changed["technologies"][1]["itemRequirements"].pop()
            if mutation == "locked_prerequisite": changed["technologies"][0]["unlocked"] = False
            if mutation == "over_budget": changed["technologies"][1]["itemRequirements"][0]["requiredItemCount"] = 6001
            self.assertIsNone(research_candidate(changed, 6000))

    def test_known_universe_matrix_fallback_only_after_fresh_prerequisite(self):
        requirements = [{"itemId": i, "requiredItemCount": 2000, "pointsPerHash": 10, "isMatrix": True} for i in range(6001, 6006)]
        state = {"selectionStateHash": "fresh", "techQueue": [1523], "currentTechId": 1523, "technologies": [
            {"techId": 1506, "unlocked": True},
            {"techId": 1507, "unlocked": False, "isQueued": False, "prerequisiteTechIds": [1506],
             "itemRequirements": requirements}]}
        self.assertEqual(1507, research_candidate(state, 6000)[0])
        state["technologies"][0]["unlocked"] = False
        self.assertIsNone(research_candidate(state, 6000))


if __name__ == "__main__":
    unittest.main()
