# Lucide C++

1,544 Lucide icons for C++20. Each icon is a ready-to-use triangle mesh. Use your own renderer or the optional Dear ImGui adapter. All icons are included, so you can skip generation.

## Use an icon

Add `include/` to your include path or link `Lucide::Core` with CMake. The core is header-only and uses only the C++ standard library.

```cpp
#include <Lucide/Icons/Download.hpp>

constexpr auto icon = Lucide::Download;
```

Icon names use PascalCase. For example, `file-code-2` becomes `FileCode2`. The [geometry example](examples/geometry.cpp) shows how to scale the vertices.

## Dear ImGui

With CMake 3.24+ and a Dear ImGui 1.90+ target named `imgui::imgui`, add Lucide to your app.

```cmake
set(LUCIDE_BUILD_IMGUI ON)
add_subdirectory(path/to/lucide-cpp)
target_link_libraries(app PRIVATE Lucide::ImGui)
```

If your ImGui target has a different name, set `LUCIDE_IMGUI_TARGET` before `add_subdirectory`.

```cpp
#include <Lucide/ImGui/Download.hpp>

// Inside an active ImGui window
Lucide::ImGui::Icon(Lucide::Download, 20.0f);
```

`Icon` uses the current text color unless you pass an `ImU32` tint as the third argument. For manual placement, use `Lucide::ImGui::AddIcon(draw, center, size, tint, Lucide::Download)`.

## Build and test

Run from the project root with CMake 3.24+.

```sh
cmake -S . -B build -DLUCIDE_BUILD_TESTS=ON -DLUCIDE_BUILD_EXAMPLES=ON
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
```

## Regenerate icons (optional)

Set up Python 3.11 once from the project root.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/requirements.txt
```

Run both commands each time you regenerate the icons.

```sh
curl -fL --remove-on-error https://registry.npmjs.org/lucide-static/-/lucide-static-0.468.0.tgz -o lucide.tgz &&
.venv/bin/python tools/generate.py lucide.tgz --output include
```

To update only a few icons, put their names before `--output`, for example `camera download`.

The first `100%` means the download finished. Watch the icon count and ETA, then wait for **`Done!`**. The generator removes `lucide.tgz` on success, error or Ctrl+C.

## Icon licenses

[Lucide ISC](licenses/Lucide-ISC.txt) and [Feather MIT](licenses/Feather-MIT.txt)
