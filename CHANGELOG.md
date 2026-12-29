# Changelog

## [v0.1.0](https://github.com/devmuaz/lucide-cpp/releases/tag/v0.1.0) — 2026-12-29

### Added

- 1,544 pregenerated C++20 icon meshes from lucide-static 0.468.0, with individual headers and a complete catalog.
- A renderer-independent `Lucide::Core` target and optional `Lucide::ImGui` adapter for Dear ImGui 1.90 and newer.
- Draw-list callbacks for host applications and ImGida controls.
- Version constants, relocatable CMake packages and verified source archives.
- Headless rendering tests, development presets and non-destructive icon verification.

### Fixed

- Failed ImGui component discovery leaves the host free to load Lucide from source.
- Headless tests support Dear ImGui 1.92.7 with obsolete functions disabled.
