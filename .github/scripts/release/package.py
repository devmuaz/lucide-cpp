"""Package the tested commit. Use --preview TAG locally to include uncommitted work."""

import argparse
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

from release import checksum, release_notes, validate_tag

ROOT = Path(__file__).resolve().parents[3]


def copy_sources(stage, preview):
    if preview:
        # Keep ignored build outputs, local environments and Git metadata out of previews.
        paths = subprocess.check_output(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"]
        )
        for name in paths.decode().split("\0"):
            if name and Path(name).is_file():
                destination = stage / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(name, destination)
    else:
        commit = os.environ["TESTED_COMMIT"]
        if (
            subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
            != commit
        ):
            raise SystemExit("Checked-out source differs from the tested commit")
        snapshot = stage.parent / "source.tar"
        subprocess.run(["git", "archive", "--output", snapshot, commit], check=True)
        subprocess.run(["tar", "-xf", snapshot, "-C", stage], check=True)


def package(tag, preview, work):
    validate_tag(tag)
    stage = work / f"lucide-cpp-{tag}"
    stage.mkdir()
    copy_sources(stage, preview)
    notes = release_notes((stage / "CHANGELOG.md").read_text(encoding="utf-8"), tag)
    (stage / "cmake/ArchiveVersion.txt").write_text(tag + "\n", encoding="utf-8")

    # Stamp the standalone header as well as the CMake metadata, only inside staging.
    build = work / "configure"
    subprocess.run(["cmake", "-S", stage, "-B", build], check=True)
    shutil.copyfile(
        build / "generated/Lucide/Version.hpp", stage / "include/Lucide/Version.hpp"
    )
    archive = work / f"{stage.name}.tar.gz"
    with tarfile.open(archive, "w:gz") as tar:
        tar.add(stage, arcname=stage.name)

    # Exercise the unpacked bytes, with no .git directory, no version override and a different path.
    unpacked = work / "unpacked"
    unpacked.mkdir()
    subprocess.run(
        ["tar", "-xzf", archive, "--strip-components=1", "-C", unpacked], check=True
    )
    env = dict(os.environ, EXPECTED_TAG=tag, LUCIDE_VERSION_REF="")
    for mode in ("core", "imgui"):
        subprocess.run(
            [sys.executable, "-B", ".github/scripts/ci/build.py", mode],
            cwd=unpacked,
            env=env,
            check=True,
        )
    standalone = work / "standalone"
    subprocess.run(
        [
            os.environ.get("CXX", "c++"),
            "-std=c++20",
            "-Iinclude",
            f'-DEXPECTED_VERSION="{tag[1:]}"',
            "tests/consumer/main.cpp",
            "-o",
            standalone,
        ],
        cwd=unpacked,
        check=True,
    )
    subprocess.run([standalone], check=True)

    output = ROOT / "build" / ("preview" if preview else "release-assets")
    output.mkdir(parents=True, exist_ok=True)
    (output / "notes.md").write_text(notes + "\n", encoding="utf-8")
    (output / f"{archive.name}.sha256").write_text(checksum(archive), encoding="ascii")
    shutil.copyfile(archive, output / archive.name)
    if not preview:
        shutil.copyfile(
            stage / ".github/scripts/release/release.py", output / "release.py"
        )
    print(f"Verified {output / archive.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", metavar="TAG")
    args = parser.parse_args()
    os.chdir(ROOT)
    with tempfile.TemporaryDirectory() as directory:
        package(
            args.preview or os.environ["GITHUB_REF_NAME"],
            bool(args.preview),
            Path(directory),
        )
