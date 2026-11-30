import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "v0.5-voyager" / "scripts" / "live"
sys.path.insert(0, str(ROOT))
from evidence import native_file_proof


def native_save(identity="synthetic-owned", tick=123, seed=42, stars=64):
    name = identity.encode("utf-8")
    assert len(name) < 128
    account = struct.pack("<i", 0) + bytes(12) + b"\0"
    descriptor = struct.pack("<q9i", 638000000000000000, 0, 10, 35, 29151, 20200403, seed, stars, 0, 1)
    raw = (b"VFSAVE" + bytes(8) + struct.pack("<iBB4iqqi", 7, 0, 1, 0, 10, 35, 29151,
           tick, 638000000000000000, 0) + account + bytes(8) + struct.pack("<ii", 13, 23)
           + account + bytes([len(name)]) + name + struct.pack("<i", 10) + descriptor)
    return raw[:6] + struct.pack("<q", len(raw)) + raw[14:]


class NativeWorldIdentityTests(unittest.TestCase):
    def test_creation_identity_matches_across_different_saved_ticks(self):
        with tempfile.TemporaryDirectory(prefix="spherewright-native-id-test-") as folder:
            first, second = Path(folder) / "a.dsv", Path(folder) / "b.dsv"
            first.write_bytes(native_save(tick=123))
            second.write_bytes(native_save(tick=456))
            a = native_file_proof(first, "synthetic-owned", include_world_identity=True)
            b = native_file_proof(second, "synthetic-owned", include_world_identity=True)
            self.assertEqual(a["nativeWorldIdentitySha256"], b["nativeWorldIdentitySha256"])
            self.assertNotEqual(a["gameTick"], b["gameTick"])
            second.write_bytes(native_save(tick=456, seed=43))
            changed = native_file_proof(second, "synthetic-owned", include_world_identity=True)
            self.assertNotEqual(a["nativeWorldIdentitySha256"], changed["nativeWorldIdentitySha256"])
            self.assertNotIn("nativeWorldIdentitySha256", native_file_proof(first, "synthetic-owned"))

    def test_wrong_identity_or_incomplete_world_descriptor_is_rejected(self):
        with tempfile.TemporaryDirectory(prefix="spherewright-native-id-test-") as folder:
            target = Path(folder) / "a.dsv"
            target.write_bytes(native_save(stars=0))
            with self.assertRaisesRegex(RuntimeError, "descriptor is invalid"):
                native_file_proof(target, "synthetic-owned", include_world_identity=True)
            target.write_bytes(native_save(identity="other"))
            with self.assertRaisesRegex(RuntimeError, "identity differs"):
                native_file_proof(target, "synthetic-owned", include_world_identity=True)


if __name__ == "__main__":
    unittest.main()
