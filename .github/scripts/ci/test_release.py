"""Run the publication logic with all GitHub CLI calls mocked."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "release"))
import release

REPO = "devmuaz/lucide-cpp"
COMMIT = "a" * 40


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.assets = Path(directory.name)
        (self.assets / "notes.md").write_text("First release\n", encoding="utf-8")
        for tag in ("v0.1.0", "v0.2.0-beta.1"):
            archive = self.assets / f"lucide-cpp-{tag}.tar.gz"
            archive.write_bytes(b"test archive")
            (self.assets / f"{archive.name}.sha256").write_text(
                release.checksum(archive)
            )

    def test_notes(self):
        changelog = (
            "## [Unreleased]\nNext\n## [v0.2.0-beta.1](url)\nBeta\n## [0.1.0]\nFirst\n"
        )
        self.assertEqual(release.release_notes(changelog, "v0.1.0"), "First")
        self.assertEqual(release.release_notes(changelog, "v0.2.0-beta.1"), "Beta")
        self.assertEqual(release.release_notes(changelog, "v0.3.0"), "Next")
        with self.assertRaises(ValueError):
            release.release_notes("## [Unreleased]\n", "v0.1.0")

    def test_invalid_tags(self):
        for tag in (
            "0.1.0",
            "v1.0",
            "v01.2.3",
            "v1.0.0-rc.01",
            "v0.1.0-",
            "v1.2.3+metadata",
            "v1.2.3/other",
            "v1.0.0-a..b",
            "v0.1.0\n",
        ):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                release.release_notes("## [Unreleased]\nNext", tag)

    @patch("release.subprocess")
    def test_publish(self, gh):
        for tag in ("v0.1.0", "v0.2.0-beta.1"):
            with self.subTest(tag=tag):
                gh.reset_mock()
                gh.check_output.side_effect = ["v0.0.1\n", COMMIT]
                release.publish(self.assets, REPO, tag, COMMIT)
                gh.run.assert_called_once()
                command = gh.run.call_args.args[0]
                self.assertEqual(command[:4], ["gh", "release", "create", tag])
                self.assertIn("--verify-tag", command)
                self.assertEqual("--prerelease" in command, "-" in tag)
                self.assertEqual("--latest=false" in command, "-" in tag)
                self.assertTrue(command[4].endswith(".tar.gz"))
                self.assertEqual(command[5], command[4] + ".sha256")

    @patch("release.subprocess")
    def test_reject_unsafe_publication(self, gh):
        for responses in (
            ["", "b" * 40],
            ["v0.1.0\n"],
            ["", subprocess.CalledProcessError(1, "gh")],
        ):
            gh.check_output.side_effect = responses
            with self.assertRaises((ValueError, subprocess.CalledProcessError)):
                release.publish(self.assets, REPO, "v0.1.0", COMMIT)
        (self.assets / "lucide-cpp-v0.1.0.tar.gz").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "checksum"):
            release.publish(self.assets, REPO, "v0.1.0", COMMIT)
        gh.run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
