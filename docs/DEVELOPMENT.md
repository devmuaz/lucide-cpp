# Developing Lucide C++

## Build and test Core

Run the commands below from the repository root with CMake 3.24+, Ninja and a C++20 compiler. No Python installation is required.

```sh
cmake --preset dev
cmake --build --preset dev
ctest --preset dev
```

Use the same three commands with `release` for an optimized build or `sanitize` for AddressSanitizer and UndefinedBehaviorSanitizer. The latter requires GCC or Clang with both runtimes. The development and sanitizer presets enable extra warnings and export `compile_commands.json`. Keep machine-specific settings in `CMakeUserPresets.json`.

For a different generator, including Visual Studio, specify the build configuration when building and testing.

```sh
cmake -S . -B build/core-tests -DLUCIDE_BUILD_TESTS=ON -DCMAKE_BUILD_TYPE=Release
cmake --build build/core-tests --config Release
ctest --test-dir build/core-tests -C Release --output-on-failure --no-tests=error
```

All options below default to `OFF`. The [dependency guide](DEPENDENCIES.md) covers installation and offline consumption.

| Option                     | Effect                                                                          |
| -------------------------- | ------------------------------------------------------------------------------- |
| `LUCIDE_BUILD_TESTS`       | Validate all meshes and, when enabled, all callbacks                            |
| `LUCIDE_BUILD_IMGUI`       | Build the static adapter against `LUCIDE_IMGUI_TARGET` (default `imgui::imgui`) |
| `LUCIDE_ENABLE_WARNINGS`   | Add private `/W4` or `-Wall -Wextra -Wpedantic` flags                           |
| `LUCIDE_ENABLE_TOOLS`      | Add optional formatting and analysis commands                                   |
| `LUCIDE_ENABLE_SANITIZERS` | Instrument Lucide's compiled targets for development                            |

Use a regular release build for distribution. An application linking an instrumented static archive must enable the sanitizer runtimes on its own executable. The test host does this automatically.

## Test Dear ImGui and ImGida

Use a local Dear ImGui source directory. The test host builds exactly one copy and runs without a display. Omit `IMGIDA_DIR` for Lucide alone. With ImGida, use Dear ImGui 1.92.7 or newer.

```sh
cmake -S tests/host -B build/integration -G Ninja -DCMAKE_BUILD_TYPE=Debug \
  -DIMGUI_DIR=/absolute/path/to/imgui -DIMGUI_DISABLE_OBSOLETE_FUNCTIONS=ON \
  -DIMGIDA_DIR=/absolute/path/to/ImGida
cmake --build build/integration
ctest --test-dir build/integration --output-on-failure --no-tests=error
```

Exercise both installed packages with the same host settings. Omit `USE_INSTALLED_IMGIDA` when testing Lucide alone.

```sh
cmake --install build/integration --prefix "$PWD/build/installed"
cmake -S tests/host -B build/consumer -G Ninja -DCMAKE_BUILD_TYPE=Debug \
  -DIMGUI_DIR=/absolute/path/to/imgui -DIMGUI_DISABLE_OBSOLETE_FUNCTIONS=ON \
  -DCMAKE_PREFIX_PATH="$PWD/build/installed" \
  -DUSE_INSTALLED_LUCIDE=ON -DUSE_INSTALLED_IMGIDA=ON
cmake --build build/consumer
ctest --test-dir build/consumer --output-on-failure --no-tests=error
```

To repeat the CI checks locally, run `python3 -B .github/scripts/ci/build.py core` or replace `core` with `imgui`, `minimum` or `sanitize`. The driver tests installed packages after moving their prefixes and exercises the gallery's Core-only fallback. Adapter modes download a verified Dear ImGui archive unless `IMGUI_DIR` is set. They never require ImGida.

## Quality checks

After configuring `dev`, use clang-format 23 and clang-tidy from a recent LLVM installation. CMake omits unavailable tools. Select specific executables with `LUCIDE_CLANG_FORMAT` or `LUCIDE_CLANG_TIDY`.

```sh
cmake --build --preset dev --target lucide-format-check
cmake --build --preset dev --target lucide-tidy
```

The `lucide-format` target rewrites handwritten C++ files in place. The tidy target checks configured Lucide translation units with Ninja or Makefiles. Configure the source test host with `-DLUCIDE_ENABLE_TOOLS=ON` to include the adapter. Verify generated headers using the generator.

## Verify or regenerate icons

Use Python 3.11 with the pinned wheel hashes. CI compares the full catalog on macOS ARM64. GEOS and floating-point differences can affect triangulation across platforms.

```sh
python3.11 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r tools/requirements.txt
.venv/bin/python -B .github/scripts/ci/generator.py
```

The test runner downloads the pinned archive or accepts a local archive path as its last argument. It runs the CLI on disposable copies. To verify just the committed catalog yourself, use a fresh download.

```sh
curl -fL --remove-on-error https://registry.npmjs.org/lucide-static/-/lucide-static-0.468.0.tgz -o lucide.tgz
.venv/bin/python tools/generate.py lucide.tgz --output include --check
```

**The generator removes the disposable `lucide.tgz` on success, failure or interruption, including in check mode.** Keep a separate copy for repeated runs. It checks the archive SHA-256 before reading SVGs. A full check reports missing, extra and changed headers without editing them.

Omit `--check` to write validated headers. For a subset, insert names before `--output`, for example `lucide.tgz camera download --output include`. Subsets leave `All.hpp` and unrelated icons alone. Generation stages the selected meshes first and rolls back replacements on write errors.

### Update the upstream collection

1. Review the new `lucide-static` npm release, artwork and license changes. Verify the upstream archive independently and compute its SHA-256.
2. Update `COLLECTION_VERSION`, `ARCHIVE_SHA256` and `ICON_COUNT` in [generate.py](../tools/generate.py) and the expected count in [tests/CMakeLists.txt](../tests/CMakeLists.txt).
3. Regenerate the full set. Review renamed and deleted icons for API compatibility, then remove obsolete generated files explicitly. Refresh counts, notices and examples where needed.
4. Run the generator tests, Core and adapter suites. Review the generated diff before committing. Treat a library version change separately.

## Version resolution

[Version.cmake](../cmake/Version.cmake) uses the first available source.

1. `LUCIDE_VERSION_OVERRIDE`, with or without the leading `v`.
2. The nearest matching version tag in Lucide's own Git history. A vendored directory does not use the parent's tags.
3. `cmake/ArchiveVersion.txt`, populated by release packaging or by Git archive substitution when available.
4. The initial development fallback `0.1.0`.

Reconfigure when switching tags. Clear a cached override with `-ULUCIDE_VERSION_OVERRIDE`. For `v0.2.0-beta.1`, `Lucide_VERSION_NUMBER` and CMake's numeric package version are `0.2.0`, while `Lucide_VERSION_FULL` is `0.2.0-beta.1`. Installed packages use `SameMinorVersion`. A request for 0.1 accepts 0.1.1 and rejects 0.2.0. Check the full string if prerelease status matters.

```cpp
#include <Lucide/Version.hpp>

constexpr int lucideMajor = Lucide::VersionMajor;
constexpr int lucideMinor = Lucide::VersionMinor;
constexpr int lucidePatch = Lucide::VersionPatch;
constexpr auto lucideVersion = Lucide::Version; // std::string_view
```

CMake builds and installs a resolved header. Direct includes from a raw checkout use the checked-in fallback. The versioned release asset stamps both the standalone header and archive metadata.

## Prepare a release

1. Review the [changelog](../CHANGELOG.md). Replace `## [Unreleased]` with the linked GitHub release tag and release date, following the format used for v0.1.0. Add a new Unreleased section when the next change lands.
2. Run the [contribution checks](../CONTRIBUTING.md) and preview the release locally on Linux or macOS. Preview includes nonignored working-tree files. It writes to `build/preview/` and never invokes GitHub.
3. After review, commit and push the changes, then push a **new** tag such as `v0.1.0` on that exact commit. A suffix such as `v0.2.0-beta.1` marks a prerelease. Use three numeric components and no build metadata.
4. The [release workflow](../.github/workflows/release.yml) runs [CI](../.github/workflows/ci.yml), packages the tested commit, tests the unpacked sources and checks the tag again before publishing. It stops on a duplicate release or moved tag. Publish corrections under a new tag.
5. Verify the published archive against its `.sha256` asset. In ImGida's `cmake/GalleryDependencies.cmake`, update the Lucide archive URL and digest together. A release asset and a GitHub-generated commit archive have different bytes. Use the hash of the exact URL you select.

```sh
bash .github/scripts/ci/check-release.sh
python3 -B .github/scripts/release/package.py --preview v0.1.0
(cd build/preview && shasum -a 256 -c lucide-cpp-v0.1.0.tar.gz.sha256)
```
