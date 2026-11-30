import sys
import importlib.util
import tempfile
import time
import unittest
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2] / "v0.5-voyager" / "scripts"
sys.path[:0] = [str(ROOT), str(ROOT / "live")]
from latest_save_driver import LatestSaveFactory


class Runtime:
    def __init__(self, root):
        self.output = Path(root)
        self.config = {"sourceTick": 120, "savePaths": {"primary": str(self.output / "owned.dsv"),
                       "lastExit": str(self.output / "last.dsv")}, "backupManifest": "current",
                       "previousCompleteBackupPath": "previous", "planetId": 104,
                       "expectedNativeVersion": "0.10.35.29151", "recoveryWindowSeconds": 3600,
                       "additionalVoyagerGameTicks": 0, "originalJourneyMaximumGameTicks": 2108000}
        self.saved = {}

    def put(self, name, value):
        if name in self.saved:
            raise RuntimeError("duplicate receipt")
        self.saved[name] = value


def open_result():
    return {"actionKind": "resume-owned-game", "terminal": True, "succeeded": True,
            "state": "completed", "actionId": "original-open"}


def paused_session():
    return {"gameLoaded": True, "ownedBySpherewright": True, "writesAllowed": False,
            "writeHealth": "quarantined", "writeQuarantineActionId": "original-open",
            "peacefulMode": "confirmed_peaceful", "sandboxMode": "confirmed_disabled",
            "gameTick": 120, "localPlanetId": 104, "sessionId": "paused", "revision": 1,
            "restartResumeAvailable": True, "restartResumeToken": "saved-data-token"}


class LatestSaveDriverTests(unittest.TestCase):
    def test_existing_launcher_selects_and_hashes_the_new_profile_inputs(self):
        def load(name):
            spec = importlib.util.spec_from_file_location("test_" + name, ROOT / "live" / (name + ".py"))
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
        run, launch = load("run"), load("launch")
        with tempfile.TemporaryDirectory(prefix="spherewright-latest-driver-") as folder:
            runtime = Runtime(folder)
            runtime.config.update(recoveryProfile="latest-saved-continuation", existingEntities={})
            self.assertIsInstance(run.create_adapter(runtime), LatestSaveFactory)
            names = {p.name for p in launch.qualified_inputs(runtime.config, Path(folder) / "input.json")}
            self.assertTrue({"latest_save_driver.py", "latest_save_policy.py", "menu_backup.py"} <= names)

    def driver(self, folder):
        driver = object.__new__(LatestSaveFactory)
        driver.runtime = Runtime(folder)
        driver.pid = 77
        driver.active = None
        driver.loaded = False
        driver.commits = []
        driver.player = lambda: {"planetId": 104}
        driver.process = lambda: {"Id": 77}
        driver.commit = lambda role, tool, args: driver.commits.append((role, tool, args)) or role
        return driver

    def test_wrong_or_unknown_open_never_submits_a_save(self):
        with tempfile.TemporaryDirectory(prefix="spherewright-latest-driver-") as folder:
            driver = self.driver(folder)
            driver.call = lambda *_: dict(paused_session(), gameTick=100)
            with self.assertRaisesRegex(RuntimeError, "open_unproved"):
                driver.verify_loaded(open_result(), time.monotonic() + 10)
            self.assertEqual([], driver.commits)
            driver.call = lambda *_: paused_session()
            result = dict(open_result(), state="outcome_unknown", succeeded=False)
            with self.assertRaisesRegex(RuntimeError, "open_unproved"):
                driver.verify_loaded(result, time.monotonic() + 10)
            self.assertEqual([], driver.commits)

    def test_no_second_load_occurs_when_preservation_receipt_is_unproved(self):
        with tempfile.TemporaryDirectory(prefix="spherewright-latest-driver-") as folder:
            driver = self.driver(folder)
            calls = []
            def call(tool, args):
                calls.append(tool)
                if tool == "spherewright_get_session_state": return paused_session()
                if tool == "spherewright_prepare_return_to_main_menu":
                    return {"prepared": True, "commitAllowedNow": True, "commitBlockers": [],
                            "preservesQuarantine": True, "preservationGameTick": 120, "planToken": "save"}
                raise AssertionError(tool)
            driver.call = call
            driver.successful_original = lambda _: {"actionKind": "return-to-main-menu", "terminal": True,
                                                    "succeeded": False, "state": "outcome_unknown"}
            primary = {"gameTick": 100, "sha256": "A", "nativeWorldIdentitySha256": "1" * 64}
            last = {"gameTick": 120, "sha256": "B", "nativeWorldIdentitySha256": "1" * 64}
            old = {"complete": True, "verified": True, "latest": {"primary": {"gameTick": 100, "sha256": "A"}}}
            current = {"complete": True, "verified": True, "latest": {
                "primary": {"gameTick": 100, "sha256": "A"}, "lastExit": {"gameTick": 120, "sha256": "B"}}}
            with patch("latest_save_driver.read", side_effect=lambda p: current if p == "current" else old), \
                 patch("latest_save_driver.native_file_proof", side_effect=[primary, last]):
                with self.assertRaisesRegex(RuntimeError, "receipt_unproved"):
                    driver.verify_loaded(open_result(), time.monotonic() + 10)
            self.assertEqual(["latest-preservation"], [x[0] for x in driver.commits])
            self.assertNotIn("spherewright_prepare_resume_owned_game", calls)

    def test_proven_preservation_and_backup_precede_fresh_remote_admission(self):
        with tempfile.TemporaryDirectory(prefix="spherewright-latest-driver-") as folder:
            driver = self.driver(folder)
            menu = {"gameLoaded": False, "restartResumeAvailable": True, "restartResumeToken": "fresh-token"}
            healthy = {"gameLoaded": True, "ownedBySpherewright": True, "writesAllowed": True,
                       "localPlanetId": 104, "gameTick": 120, "sessionId": "healthy"}
            remote_plan = {"prepared": True, "userConfirmationRequired": True, "commitAllowedNow": False,
                "planToken": "remote", "confirmationDigest": "digest", "commitBlockers": [{"code": "USER_CONFIRMATION_REQUIRED"}],
                "remotePrimaryRecoveryAuthorizationUsed": True, "discardedUnstoredProgressGameTicks": 0,
                "recoveryMode": "authorize_remote_primary_recovery", "exactEmbeddedIdentityVerified": True,
                "sourceGameVersion": "0.10.35.29151", "targetGameVersion": "0.10.35.29151",
                "successfulOutboundSurfaceSourceUsed": False, "completedSavedLandingAdmissionUsed": False,
                "failedLandingRecoveryAuthorizationUsed": False, "nativeOriginalOutcomeProved": False,
                "candidateGameTick": 120, "minimumGameTick": 120, "additionalVoyagerGameTicks": 0,
                "originalJourneyMaximumGameTicks": 2108000, "effectiveJourneyMaximumGameTicks": 2108000,
                "expectedPlanetId": 104}
            def call(tool, args):
                if tool == "spherewright_get_session_state":
                    if not driver.commits: return paused_session()
                    return healthy if driver.commits[-1][0] == "latest-remote" else menu
                if tool == "spherewright_prepare_return_to_main_menu":
                    return {"prepared": True, "commitAllowedNow": True, "commitBlockers": [],
                            "preservesQuarantine": True, "preservationGameTick": 120, "planToken": "save"}
                if tool == "spherewright_prepare_resume_owned_game": return remote_plan
                raise AssertionError(tool)
            driver.call = call
            driver.successful_original = lambda handle: ({"actionId": "save-action", "succeeded": True}
                if handle == "latest-preservation" else {"actionId": "remote-action", "succeeded": True})
            primary = {"gameTick": 100, "sha256": "A", "nativeWorldIdentitySha256": "1" * 64}
            last = {"gameTick": 120, "sha256": "B", "nativeWorldIdentitySha256": "1" * 64}
            saved_primary = {"gameTick": 120, "sha256": "C", "nativeWorldIdentitySha256": "1" * 64}
            saved_exit = {"gameTick": 120, "sha256": "D", "nativeWorldIdentitySha256": "1" * 64}
            old = {"complete": True, "verified": True, "latest": {"primary": {"gameTick": 100, "sha256": "A"}}}
            current = {"complete": True, "verified": True, "latest": {
                "primary": {"gameTick": 100, "sha256": "A"}, "lastExit": {"gameTick": 120, "sha256": "B"}}}
            def backup(runtime, prior, saved, observe, output, sha, put, need):
                self.assertEqual("save-action", saved["actionId"])
                self.assertTrue(observe())
                self.assertEqual(["latest-preservation"], [x[0] for x in driver.commits])
                return {"rows": [1, 2]}
            with patch("latest_save_driver.read", side_effect=lambda p: current if p == "current" else old), \
                 patch("latest_save_driver.native_file_proof", side_effect=[primary, last, saved_primary, saved_exit]), \
                 patch("latest_save_driver.create_menu_backup", side_effect=backup):
                loaded = driver.verify_loaded(open_result(), time.monotonic() + 10)
            self.assertEqual("healthy", loaded["sessionId"])
            self.assertEqual(["latest-preservation", "latest-remote"], [x[0] for x in driver.commits])
            self.assertTrue(driver.commits[1][2]["userConfirmedInConversation"])

    def test_first_research_requires_matching_native_budget_and_original_receipt(self):
        with tempfile.TemporaryDirectory(prefix="spherewright-latest-driver-") as folder:
            driver = self.driver(folder)
            driver.ctx = {"sessionId": "healthy", "planetId": 104}
            driver.runtime.config["firstOperation"] = {"maximumPerMatrix": 6000}
            requirements = [{"itemId": i, "requiredItemCount": 3000, "pointsPerHash": 20, "isMatrix": True} for i in range(6001, 6006)]
            progression = {"selectionStateHash": "fresh", "capturedAtGameTick": 121, "techQueue": [], "currentTechId": 0,
                "technologies": [{"techId": 1522, "unlocked": True}, {"techId": 1523, "unlocked": False,
                    "isQueued": False, "prerequisiteTechIds": [1522], "itemRequirements": requirements}]}
            plan = {"prepared": True, "commitAllowedNow": True, "commitBlockers": [], "researchQueueReadbackVersion": 1,
                    "itemBudget": [{"itemId": i, "count": 3000, "direction": "research-consumption"} for i in range(6001, 6006)]}
            driver.call = lambda tool, args: progression if tool == "spherewright_get_progression_state" else plan
            work = driver.prepare_first_work({}, time.monotonic() + 10)
            self.assertEqual("select-research", work["action_kind"])
            result = {"terminal": True, "succeeded": True, "actionKind": "select-research", "actionId": "research",
                "completedAtGameTick": 122, "researchQueueReadback": {"beforeQueue": [], "afterQueue": [1523],
                    "researchProgressPreserved": True, "inventoryPreserved": True, "capturedAtGameTick": 122}}
            self.assertTrue(driver.verify_progress(work, result))
            self.assertTrue(driver.runtime.saved["actual-progress.private.json"]["verified"])
            plan["itemBudget"][0]["count"] = 6001
            with self.assertRaisesRegex(RuntimeError, "budget_or_native_plan_changed"):
                driver.prepare_first_work({}, time.monotonic() + 10)

    def test_startup_failure_keeps_only_a_healthy_uncontested_writer(self):
        with tempfile.TemporaryDirectory(prefix="spherewright-latest-driver-") as folder:
            driver = self.driver(folder)
            driver.loaded = True
            driver.c = object()
            driver.ctx = {"sessionId": "healthy", "planetId": 104}
            driver.call = lambda *_: {"gameLoaded": True, "ownedBySpherewright": True, "writesAllowed": True,
                                     "sessionId": "healthy", "localPlanetId": 104}
            calls = []
            driver.await_next_plan = lambda: calls.append("same-writer")
            driver.retain_healthy_world_after_startup_failure(SimpleNamespace(unresolved_commit=True))
            self.assertEqual([], calls)
            driver.retain_healthy_world_after_startup_failure(SimpleNamespace(unresolved_commit=False))
            self.assertEqual(["same-writer"], calls)
            self.assertTrue(driver.runtime.saved["startup-failure-healthy-hold.private.json"]["noReload"])


if __name__ == "__main__":
    unittest.main()
