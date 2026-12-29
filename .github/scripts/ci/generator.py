"""Check icon reproducibility. Pass a local archive to run offline."""

import argparse
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import generate

archive = None


class GeneratorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if archive:
            cls.contents = archive.read_bytes()
        else:
            name = f"lucide-static-{generate.COLLECTION_VERSION}.tgz"
            url = f"https://registry.npmjs.org/lucide-static/-/{name}"
            cls.contents = subprocess.check_output(
                ["curl", "-fsSL", "--max-time", "60", url]
            )

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.output = Path(directory.name) / "include"
        self.root = self.output / "Lucide"
        self.download = Path(directory.name) / "lucide.tgz"

    def invoke(self, *args, error=None, output=None):
        # The CLI intentionally removes the .tgz even on failure.
        if not self.download.exists():
            self.download.write_bytes(self.contents)
        result = subprocess.run(
            [
                sys.executable,
                generate.__file__,
                self.download,
                *args,
                "--output",
                output or self.output,
            ],
            text=True,
            capture_output=True,
        )
        self.assertFalse(self.download.exists())
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(error, result.stderr)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_committed_headers(self):
        self.invoke("--check", output=ROOT / "include")

    def test_subset(self):
        self.invoke("camera", "download")
        expected = {
            Path(folder, name + ".hpp")
            for folder in ("Icons", "ImGui")
            for name in ("Camera", "Download")
        }
        self.assertEqual(
            {p.relative_to(self.root) for p in self.root.rglob("*.hpp")}, expected
        )
        for path in expected:
            self.assertEqual(
                (self.root / path).read_bytes(),
                (ROOT / "include/Lucide" / path).read_bytes(),
            )
        camera = self.root / "Icons/Camera.hpp"
        camera.write_bytes(b"modified")
        self.invoke("camera", "--check", error="modified:")
        self.invoke("download", "--check")
        self.assertEqual(camera.read_bytes(), b"modified")

    def test_catalog_differences(self):
        # Use a miniature catalog to exercise all three diagnostics together.
        self.invoke("camera")
        other = self.output / "copy"
        (other / "ImGui").mkdir(parents=True)
        (other / "ImGui/Camera.hpp").write_bytes(b"modified")
        (other / "ImGui/Extra.hpp").touch()
        self.assertCountEqual(
            list(generate.differences(self.root, other, full=True)),
            [
                ("missing", Path("Icons/Camera.hpp")),
                ("modified", Path("ImGui/Camera.hpp")),
                ("additional", Path("ImGui/Extra.hpp")),
            ],
        )

    def test_errors(self):
        self.download.write_bytes(b"invalid")
        self.invoke(error="archive does not match")
        self.invoke("camera", "no-such-icon", error="unknown icons")
        self.assertFalse(self.root.exists())

    def test_archive_cleanup(self):
        parser = argparse.ArgumentParser()
        self.download.write_bytes(self.contents)
        with (
            self.assertRaises(KeyboardInterrupt),
            generate.checked_archive(self.download, parser),
        ):
            raise KeyboardInterrupt
        self.assertFalse(self.download.exists())
        self.download.write_bytes(self.contents)
        with generate.checked_archive(self.download, parser):
            replacement = self.download.with_suffix(".new")
            replacement.write_bytes(b"unrelated")
            replacement.replace(self.download)
        self.assertEqual(self.download.read_bytes(), b"unrelated")

    def test_rollback(self):
        (self.root / "Icons").mkdir(parents=True)
        camera = self.root / "Icons/Camera.hpp"
        camera.write_bytes(b"original")
        # A conflict late in the install must undo both changes and additions.
        (self.root / "ImGui/Camera.hpp").mkdir(parents=True)
        self.invoke("camera", "download", error="Error:")
        self.assertEqual(camera.read_bytes(), b"original")
        self.assertFalse((self.root / "Icons/Download.hpp").exists())


if __name__ == "__main__":
    if len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
        archive = Path(sys.argv.pop(1))
    unittest.main()
