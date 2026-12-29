"""Build and test one CI configuration from the current source tree."""

import argparse
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path, PurePath

ROOT = Path(__file__).resolve().parents[3]
IMGUI = {
    "1.90": "170986e6a4b83d165bfc1d33c2c5a5bc2d67e5b97176287485c51a2299249296",
    "1.92.7": "b21b14ce1ef6dd4d85fa54f68f8449a9be94f3b453aba7fe4ea2a9764e43a5ef",
}


def imgui_source(version, work):
    # Download only for an explicit host test. Allow a local copy for offline runs.
    if os.environ.get("IMGUI_DIR"):
        source = Path(os.environ["IMGUI_DIR"]).resolve()
        header = (source / "imgui.h").read_text(encoding="utf-8")
        match = re.search(r'^#define IMGUI_VERSION\s+"([^"]+)"', header, re.MULTILINE)
        if not match or match[1] != ("1.90.0" if version == "1.90" else version):
            raise SystemExit(f"Expected Dear ImGui {version} in {source}")
        return source
    url = f"https://codeload.github.com/ocornut/imgui/tar.gz/refs/tags/v{version}"
    archive = work / "imgui.tar.gz"
    subprocess.run(
        ["curl", "-fsSL", "--retry", "3", "--max-time", "90", url, "-o", archive],
        check=True,
    )
    if hashlib.sha256(archive.read_bytes()).hexdigest() != IMGUI[version]:
        raise SystemExit(f"Incorrect SHA-256 for Dear ImGui {version}")
    subprocess.run(["cmake", "-E", "tar", "xf", archive], cwd=work, check=True)
    return work / f"imgui-{version}"


def configure(source, build, **options):
    command = ["cmake", "-S", ROOT / source, "-B", build]
    for key, value in options.items():
        # CMake cache strings may be parsed again by FetchContent on Windows.
        if isinstance(value, PurePath):
            value = value.as_posix()
        command.append(f"-D{key}={value}")
    try:
        subprocess.run(command, check=True)
    except subprocess.CalledProcessError:
        # Preserve compiler probe diagnostics before the temporary build is removed.
        for name in ("CMakeConfigureLog.yaml", "CMakeError.log"):
            log = build / "CMakeFiles" / name
            if log.is_file():
                print(log.read_text(encoding="utf-8", errors="replace")[-8192:], file=sys.stderr)
        raise


def test(build, config, *suites):
    subprocess.run(
        ["cmake", "--build", build, "--config", config, "--parallel", "4"], check=True
    )
    # Require each named suite independently, even when others are present.
    for suite in suites:
        subprocess.run(
            [
                "ctest",
                "--test-dir",
                build,
                "-C",
                config,
                "--output-on-failure",
                "--no-tests=error",
                "-R",
                f"^Lucide[.]{suite}$",
            ],
            check=True,
        )


def run(mode, work):
    sanitize = mode == "sanitize"
    config = "Debug" if sanitize else "Release"
    override = os.environ.get("LUCIDE_VERSION_REF", "")
    expected = os.environ.get("EXPECTED_TAG", override)
    build = work / "source"
    options = dict(
        CMAKE_BUILD_TYPE=config,
        LUCIDE_ENABLE_WARNINGS="ON",
        LUCIDE_VERSION_OVERRIDE=override,
    )
    if mode == "core":
        configure(
            ".", build, **options, LUCIDE_BUILD_TESTS="ON", LUCIDE_ENABLE_TOOLS="ON"
        )
        test(build, config, "Geometry")
        if os.environ.get("CHECK_FORMAT"):
            subprocess.run(
                [
                    "cmake",
                    "--build",
                    build,
                    "--config",
                    config,
                    "--target",
                    "lucide-format-check",
                ],
                check=True,
            )
        fetch = work / "fetch"
        configure(
            "tests/consumer",
            fetch,
            CMAKE_BUILD_TYPE=config,
            EXPECTED_TAG=expected,
            FETCHCONTENT_SOURCE_DIR_LUCIDE=ROOT,
            LUCIDE_VERSION_OVERRIDE=override,
        )
        test(fetch, config, "Consumer")
    else:
        version = "1.90" if mode == "minimum" else "1.92.7"
        host = dict(
            IMGUI_DIR=imgui_source(version, work), IMGUI_DISABLE_OBSOLETE_FUNCTIONS="ON"
        )
        configure(
            "tests/host",
            build,
            **options,
            **host,
            LUCIDE_ENABLE_SANITIZERS="ON" if sanitize else "OFF",
        )
        test(build, config, "Geometry", "ImGui", "Host")
        if sanitize or mode == "minimum":
            return

    prefix = work / "install"
    subprocess.run(
        ["cmake", "--install", build, "--config", config, "--prefix", prefix],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    relocated = prefix.rename(work / "relocated prefix")
    for name in ("LICENSE", "Lucide-ISC.txt", "Feather-MIT.txt"):
        if not (relocated / "share/licenses/Lucide" / name).is_file():
            raise SystemExit(f"Missing installed license {name}")
    configure(
        "tests/package",
        work / "package",
        CMAKE_PREFIX_PATH=relocated,
        WITH_IMGUI="ON" if mode == "imgui" else "OFF",
    )
    consumer = work / "installed"
    if mode == "core":
        configure(
            "tests/package",
            work / "fallback",
            CMAKE_PREFIX_PATH=relocated,
            FALLBACK_SOURCE=ROOT,
        )
        configure(
            "tests/consumer",
            consumer,
            CMAKE_BUILD_TYPE=config,
            CMAKE_PREFIX_PATH=relocated,
            EXPECTED_TAG=expected,
        )
        test(consumer, config, "Consumer")
    else:
        configure(
            "tests/host",
            consumer,
            **host,
            CMAKE_BUILD_TYPE=config,
            CMAKE_PREFIX_PATH=relocated,
            USE_INSTALLED_LUCIDE="ON",
        )
        test(consumer, config, "Host")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("core", "imgui", "minimum", "sanitize"))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=os.environ.get("RUNNER_TEMP")) as directory:
        run(args.mode, Path(directory))
