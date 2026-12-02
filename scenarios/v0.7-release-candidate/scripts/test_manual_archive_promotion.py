"""Check the allowed promotion source changes before either MCP starts."""
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import verify_manual_archive_interface as promotion


class ManualArchivePromotionTests(unittest.TestCase):
    def test_clean_promotion_rejects_dirty_or_modified_code_before_launch(self):
        baseline = dict(productVersion="0.7.0", sourceCommit="a" * 40, sourceDirty=False)
        for candidate, refusal in (
            (dict(productVersion="1.0.0", sourceCommit="a" * 40, sourceDirty=True), "two clean source cohorts"),
            (dict(productVersion="1.0.0", sourceCommit="b" * 40, sourceDirty=False), "beyond the product version file"),
        ):
            with self.subTest(candidate=candidate), tempfile.TemporaryDirectory() as folder:
                args = SimpleNamespace(output=Path(folder) / "report", baseline_archive=Path("baseline.zip"),
                    candidate_archive=Path("candidate.zip"), baseline_sha256="1" * 64,
                    candidate_sha256="2" * 64, require_clean_promotion=True)
                with patch.object(promotion, "extract_manifest_mcp", side_effect=[baseline, candidate]), \
                     patch.object(promotion.subprocess, "check_output", side_effect=[b"", b"changed-code.cs\n"]), \
                     patch.object(promotion, "capture_metadata") as capture:
                    with self.assertRaisesRegex(RuntimeError, refusal):
                        promotion.verify(args)
                    capture.assert_not_called()

    def test_accepts_only_the_version_constant_in_a_descendant_commit(self):
        cohorts = {
            "baseline": dict(productVersion="0.7.0", sourceSha="a" * 40, sourceDirty=False),
            "candidate": dict(productVersion="1.0.0", sourceSha="b" * 40, sourceDirty=False),
        }
        path = b"M\tsrc/Spherewright.Contracts/Versioning/SpherewrightProduct.cs\n"
        before = b'public const string CurrentVersion = "0.7.0";\n'
        after = b'public const string CurrentVersion = "1.0.0";\n'
        with patch.object(promotion.subprocess, "check_output", side_effect=[b"", path, before, after]):
            self.assertEqual("version-constant-only", promotion.validate_clean_promotion(cohorts))
        with patch.object(promotion.subprocess, "check_output", side_effect=[b"", path, before, after + b"// changed\n"]):
            with self.assertRaisesRegex(RuntimeError, "more than the exact product version constant"):
                promotion.validate_clean_promotion(cohorts)

    def test_clean_promotion_accepts_the_new_versioned_changelog_and_exact_build_prefix(self):
        cohorts = {
            "baseline": dict(productVersion="0.7.0", sourceSha="a" * 40, sourceDirty=False),
            "candidate": dict(productVersion="1.0.0", sourceSha="b" * 40, sourceDirty=False),
        }
        paths = (b"M\tDirectory.Build.props\nA\tpackaging/thunderstore/changelog/1.0.0.md\n"
                 b"M\tsrc/Spherewright.Contracts/Versioning/SpherewrightProduct.cs\n")
        constants = [b'public const string CurrentVersion = "0.7.0";\n',
                     b'public const string CurrentVersion = "1.0.0";\n']
        props = [b"<Project><VersionPrefix>0.7.0</VersionPrefix></Project>\n",
                 b"<Project><VersionPrefix>1.0.0</VersionPrefix></Project>\n"]
        with patch.object(promotion.subprocess, "check_output", side_effect=[b"", paths, *constants, *props]):
            self.assertEqual("version-and-packaging-metadata-only", promotion.validate_clean_promotion(cohorts))
        with patch.object(promotion.subprocess, "check_output",
                          side_effect=[b"", paths, *constants, props[0], props[1] + b"<!-- extra -->"]):
            with self.assertRaisesRegex(RuntimeError, "more than the exact build version prefix"):
                promotion.validate_clean_promotion(cohorts)
        with patch.object(promotion.subprocess, "check_output",
                          side_effect=[b"", paths.replace(b"changelog/1.0.0.md", b"changelog/0.7.0.md")]):
            with self.assertRaisesRegex(RuntimeError, "beyond the product version file"):
                promotion.validate_clean_promotion(cohorts)


if __name__ == "__main__":
    unittest.main()
