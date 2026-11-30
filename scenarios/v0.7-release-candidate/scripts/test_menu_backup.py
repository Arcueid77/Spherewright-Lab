import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from menu_backup import create_menu_backup


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest().upper()


def put(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(value, stream)


def need(value, reason):
    if not value:
        raise RuntimeError(reason)


class Runtime:
    def __init__(self, root):
        self.source = root / "source"
        self.source.write_bytes(b"newer owned data")
        self.config = {"sourceTick": 123, "sourceSha": "a" * 40,
                       "savePaths": {"primary": "private", "lastExit": "private"}}

    def protected_paths(self):
        return {self.source.resolve()}

    def native_proofs(self):
        return {"primary": {"gameTick": 123}, "lastExit": {"gameTick": 123}}


def receipt():
    return {"actionKind": "return-to-main-menu", "terminal": True, "succeeded": True,
            "state": "completed", "completedAtGameTick": 123,
            "mainMenuReturnReadback": {"savedGameTick": 123, "normalSaveConfirmed": True,
                "completeSaveVerified": True, "nativeEndRequested": True, "mainMenuVerified": True}}


class MenuBackupTests(unittest.TestCase):
    def test_current_exact_menu_cut_is_backed_up_and_not_overwritten(self):
        with tempfile.TemporaryDirectory(prefix="spherewright-menu-backup-") as folder:
            root = Path(folder)
            runtime = Runtime(root)
            old = root / "old-backup"
            old.write_bytes(b"older data")
            prior = {"complete": True, "verified": True, "rows": [{"originalPath": str(runtime.source),
                     "backupPath": str(old), "bytes": old.stat().st_size, "sha256": sha(old)}]}
            result = create_menu_backup(runtime, prior, receipt(), lambda: True, root / "new", sha, put, need)
            self.assertTrue(result["verified"])
            self.assertEqual(b"older data", old.read_bytes())
            self.assertEqual(b"newer owned data", Path(result["rows"][0]["backupPath"]).read_bytes())
            with self.assertRaises(FileExistsError):
                create_menu_backup(runtime, prior, receipt(), lambda: True, root / "new", sha, put, need)

    def test_unknown_action_or_loaded_world_never_creates_a_backup_claim(self):
        with tempfile.TemporaryDirectory(prefix="spherewright-menu-backup-") as folder:
            root = Path(folder)
            runtime = Runtime(root)
            prior = {"complete": True, "verified": True, "rows": []}
            bad = receipt()
            bad["state"] = "outcome_unknown"
            with self.assertRaisesRegex(RuntimeError, "receipt_unproved"):
                create_menu_backup(runtime, prior, bad, lambda: True, root / "bad", sha, put, need)
            with self.assertRaisesRegex(RuntimeError, "idle_menu_unproved"):
                create_menu_backup(runtime, prior, receipt(), lambda: False, root / "loaded", sha, put, need)
            self.assertFalse((root / "bad").exists())
            self.assertFalse((root / "loaded").exists())

    def test_changed_source_during_final_menu_check_cannot_publish_manifest(self):
        with tempfile.TemporaryDirectory(prefix="spherewright-menu-backup-") as folder:
            root = Path(folder)
            runtime = Runtime(root)
            prior = {"complete": True, "verified": True, "rows": []}
            calls = 0
            def observe():
                nonlocal calls
                calls += 1
                if calls == 2:
                    runtime.source.write_bytes(b"concurrent change")
                return True
            with self.assertRaisesRegex(RuntimeError, "final_verification_failed"):
                create_menu_backup(runtime, prior, receipt(), observe, root / "partial", sha, put, need)
            self.assertFalse((root / "partial/manifest.private.json").exists())


if __name__ == "__main__":
    unittest.main()
