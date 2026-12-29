# Lucide C++

[![CI](https://github.com/devmuaz/lucide-cpp/actions/workflows/ci.yml/badge.svg)](https://github.com/devmuaz/lucide-cpp/actions/workflows/ci.yml)
[![C++20](https://img.shields.io/badge/C%2B%2B-20-00599C?logo=cplusplus&logoColor=white)](docs/USAGE.md)
[![CMake 3.24+](https://img.shields.io/badge/CMake-3.24%2B-064F8C?logo=cmake)](docs/DEVELOPMENT.md)
[![MIT](https://img.shields.io/github/license/devmuaz/lucide-cpp)](LICENSE)
[![Open issues](https://img.shields.io/github/issues-raw/devmuaz/lucide-cpp?label=open%20issues)](https://github.com/devmuaz/lucide-cpp/issues)

Use **1,544 [Lucide](https://lucide.dev/) icons** as C++20 triangle meshes. All geometry ships in the repository. Your application can draw it directly or use the optional Dear ImGui adapter. No font files, SVG parser, Python or downloads are needed at runtime.

| Target | What it provides | Requirements |
| --- | --- | --- |
| `Lucide::Core` | Header-only meshes, indices and contours | C++20 standard library |
| `Lucide::ImGui` | Static adapter, layout helper and per-icon callbacks | Core and one host Dear ImGui 1.90+ target |

[Usage and custom rendering](docs/USAGE.md) · [Dependencies and offline builds](docs/DEPENDENCIES.md) · [Development](docs/DEVELOPMENT.md) · [Changelog](CHANGELOG.md)

## Use one icon

Add `include/` to your compiler's include path. Each icon has its own header. Names use PascalCase, so `file-code-2` becomes `FileCode2`.

```cpp
#include <Lucide/Icons/Download.hpp>

constexpr auto icon = Lucide::Download;
static_assert(icon.viewBoxSize == 24);
```

Use `<Lucide/All.hpp>` for the entire mesh catalog. A [custom renderer](docs/USAGE.md#draw-with-your-own-renderer) can read `icon.vertices` and draw one triangle for each triple in `icon.triangles`.

## Install with CMake

Use CMake 3.24 or newer. Pick one method after creating your application target.

### FetchContent

The example below shows the **planned first release**. Once published, use the archive and SHA-256 from [Releases](https://github.com/devmuaz/lucide-cpp/releases) and set `LUCIDE_SHA256` to the verified digest. For a local checkout now, pass `-DFETCHCONTENT_SOURCE_DIR_LUCIDE=/absolute/path/to/lucide-cpp` or use the next example.

```cmake
include(FetchContent)
FetchContent_Declare(Lucide
    URL https://github.com/devmuaz/lucide-cpp/releases/download/v0.1.0/lucide-cpp-v0.1.0.tar.gz
    URL_HASH "SHA256=${LUCIDE_SHA256}")
FetchContent_MakeAvailable(Lucide)
target_link_libraries(my_app PRIVATE Lucide::Core)
```

### Vendored sources

```cmake
add_subdirectory(extern/lucide-cpp EXCLUDE_FROM_ALL)
target_link_libraries(my_app PRIVATE Lucide::Core)
```

### Installed package

Install [Core or the optional adapter](docs/DEPENDENCIES.md#install-a-package) and point `CMAKE_PREFIX_PATH` at its prefix.

```cmake
find_package(Lucide 0.1 CONFIG REQUIRED)
target_link_libraries(my_app PRIVATE Lucide::Core)
```

## Dear ImGui

Define your Dear ImGui target first. Lucide defaults to `imgui::imgui`. For a custom target, set `LUCIDE_IMGUI_TARGET` before adding Lucide. For FetchContent, set both options before `FetchContent_MakeAvailable`.

```cmake
set(LUCIDE_IMGUI_TARGET my_imgui)
set(LUCIDE_BUILD_IMGUI ON)
add_subdirectory(extern/lucide-cpp EXCLUDE_FROM_ALL)
target_link_libraries(my_app PRIVATE Lucide::ImGui)
```

Inside an active ImGui window, reserve a square and draw a mesh in the current text color.

```cpp
#include <Lucide/ImGui/Download.hpp>

void Toolbar() {
    Lucide::ImGui::Icon(Lucide::Download, 20.0f);
}
```

## ImGida

[ImGida](https://github.com/devmuaz/ImGida) is optional. Link `ImGida::ImGida` and `Lucide::ImGui` to your app with [one shared Dear ImGui 1.92.7+ target](docs/DEPENDENCIES.md#share-dear-imgui-with-imgida). Both controls below use the same callback.

```cpp
#include <ImGida/Button.hpp>
#include <Lucide/ImGui/Download.hpp>

bool DownloadButton() {
    ImGida::DrawIcon(Lucide::ImGui::Download, 20);
    return ImGida::Button("download", "Download", {.icon = Lucide::ImGui::Download});
}
```

## Build and test

The Ninja presets build Core tests offline. Use `release` for optimized builds or `sanitize` for ASan and UBSan.

```sh
cmake --preset dev
cmake --build --preset dev
ctest --preset dev
```

The [development guide](docs/DEVELOPMENT.md) covers optional adapter tests, formatting and regeneration. The C++ library has its own [tag-driven version](docs/DEVELOPMENT.md#version-resolution), initially `0.1.0`. CMake packages use `SameMinorVersion`. The separate icon collection remains at `lucide-static` 0.468.0.

## License

The C++ implementation uses the [MIT License](LICENSE). Keep the [Lucide ISC](licenses/Lucide-ISC.txt) and [Feather MIT](licenses/Feather-MIT.txt) notices with the icons.
