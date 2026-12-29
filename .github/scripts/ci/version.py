"""Check version resolution without creating commits or tags."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


class VersionTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.source = Path(temporary.name) / "vendor/lucide"
        (self.source / "cmake").mkdir(parents=True)
        self.archive = self.source / "cmake/ArchiveVersion.txt"
        (self.source / "version.cmake").write_text(
            "cmake_minimum_required(VERSION 3.24)\n"
            'include("${MODULE}")\n'
            'lucide_resolve_version("${CMAKE_CURRENT_SOURCE_DIR}")\n'
            'message(STATUS "${Lucide_VERSION_NUMBER} / ${Lucide_VERSION_FULL}")\n',
            encoding="utf-8",
        )

    def resolve(self, override="", *options, env=None):
        return subprocess.run(
            [
                "cmake",
                f"-DMODULE={ROOT / 'cmake/Version.cmake'}",
                f"-DLUCIDE_VERSION_OVERRIDE={override}",
                *options,
                "-P",
                "version.cmake",
            ],
            cwd=self.source,
            env=env,
            capture_output=True,
            text=True,
        )

    def check_version(self, expected, *args, **kwargs):
        result = self.resolve(*args, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f"{expected.split('-')[0]} / {expected}\n", result.stdout)

    def test_archive_and_override(self):
        self.check_version("0.1.0")
        self.archive.write_text("$Format:%(describe:tags)$", encoding="utf-8")
        self.check_version("0.1.0")
        self.archive.write_text("v2.3.1-beta.2\n", encoding="utf-8")
        self.check_version("2.3.1-beta.2")
        self.check_version("0.1.0", "v0.1.0")
        self.check_version("0.2.0-beta.1", "v0.2.0-beta.1")
        self.check_version("1.2.3-rc.0", "1.2.3-rc.0")

    def test_git_precedence_and_host_isolation(self):
        # Simulate a parent's Git environment and the output of git describe.
        parent = self.source.parent.parent / ".git"
        parent.mkdir()
        env = dict(os.environ, GIT_DIR=str(parent), GIT_COMMON_DIR=str(parent))
        if os.name == "nt":
            git = parent / "git.cmd"
            script = (
                '@echo off\nif "%1"=="--version" (echo git version 2.45.0 & exit /b 0)\n'
                "if defined GIT_DIR (echo v9.9.9 & exit /b 0)\n"
                "if defined GIT_COMMON_DIR (echo v9.9.9 & exit /b 0)\n"
                "echo v3.2.1-rc.2\n"
            )
        else:
            git = parent / "git"
            script = (
                '#!/bin/sh\nif [ "$1" = --version ]; then echo "git version 2.45.0"; exit 0; fi\n'
                'if [ -n "$GIT_DIR$GIT_COMMON_DIR" ]; then echo v9.9.9; exit 0; fi\n'
                '[ "$1" = --git-dir=.git ] && [ "$2" = describe ] || exit 1\n'
                "echo v3.2.1-rc.2\n"
            )
        git.write_text(script, encoding="utf-8")
        git.chmod(0o755)
        option = f"-DGIT_EXECUTABLE={git}"
        self.archive.write_text("v1.2.3\n", encoding="utf-8")
        self.check_version("1.2.3", "", option, env=env)
        (self.source / ".git").touch()  # A submodule's .git is a file.
        self.check_version("3.2.1-rc.2", "", option, env=env)
        self.check_version("2.0.0", "v2.0.0", option, env=env)
        self.check_version("1.2.3", "", "-DCMAKE_DISABLE_FIND_PACKAGE_Git=ON")

    def test_invalid_versions(self):
        for tag in (
            "v1.0",
            "vv1.0.0",
            "v01.0.0",
            "v1.0.0-rc.01",
            "v1.0.0-rc..1",
            "v1.0.0/other",
            "v1.0.0-",
            "v1.2.3+metadata",
        ):
            with self.subTest(tag=tag):
                self.assertNotEqual(self.resolve(tag).returncode, 0)
        self.archive.write_text("v1.0.0-rc.01\n", encoding="utf-8")
        self.assertNotEqual(self.resolve().returncode, 0)


if __name__ == "__main__":
    unittest.main()
