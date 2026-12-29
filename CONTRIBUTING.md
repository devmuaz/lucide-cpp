# Contributing to Lucide C++

For a bug, include a small reproducer, the library version, platform, compiler and integration method. For rendering issues, include the icon name, size, tint, display scale, Dear ImGui revision and relevant configuration. A screenshot helps.

## Build and test

Use CMake 3.24+, Ninja, C++20 and clang-format 23.

```sh
cmake --preset dev
cmake --build --preset dev
ctest --preset dev
cmake --build --preset dev --target lucide-format-check
```

Run the [headless tests](docs/DEVELOPMENT.md#test-dear-imgui-and-imgida) for adapter changes. For build or release changes run `bash .github/scripts/ci/check-release.sh`, `python3 -B .github/scripts/ci/build.py core` and `actionlint`.

## Make a change

- Keep Core renderer-independent and usable with just an include path. Applications supply one Dear ImGui target. Preserve public names, headers and callback signatures.
- Pair fixes with regression tests that run in Release builds.
- Change [the generator](tools/generate.py) for geometry work. Follow the [regeneration guide](docs/DEVELOPMENT.md#verify-or-regenerate-icons) and include the verified output. Preserve both icon notices.
- For user-visible changes, update examples and add a short entry under **Unreleased** in the [changelog](CHANGELOG.md). Create that section above the latest release if needed.

In the pull request, explain the behavior change, compatibility impact and tests run. Keep unrelated edits separate. Maintainers can use the [release checklist](docs/DEVELOPMENT.md#prepare-a-release).
