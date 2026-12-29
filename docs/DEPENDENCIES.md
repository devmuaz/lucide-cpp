# Lucide C++ dependencies

Core needs a C++20 compiler and standard library. CMake users need 3.24 or newer. A normal build reads only local files. The optional adapter requires a Dear ImGui 1.90+ target supplied by the application. ImGida is an independent consumer.

## One Dear ImGui target

Create one Dear ImGui target in the host and use it everywhere. It must expose its include directories and configuration definitions to consumers. Use the same revision, `imconfig.h`, index and texture types, and build settings for the application, adapter and backends. For example, put `IMGUI_DISABLE_OBSOLETE_FUNCTIONS` on the host target as a public definition if enabled.

The application owns the context, fonts, textures, backends and frame loop. Lucide neither downloads nor compiles another Dear ImGui. Source and installed builds default to `imgui::imgui`. Select a custom host with `set(LUCIDE_IMGUI_TARGET my_imgui)` before adding or finding Lucide.

## Install a package

For Core alone, run the following commands in the Lucide checkout. Installation copies the headers, package configuration and licenses.

```sh
cmake -S . -B build/core
cmake --install build/core --prefix "$PWD/build/prefix"
```

For a package with the static adapter, install from a host project that defines the Dear ImGui target and adds Lucide with `LUCIDE_BUILD_IMGUI=ON`. Leave off `EXCLUDE_FROM_ALL` so the install rules run. The bundled test host provides a minimal example. Use a fresh prefix and your own matching Dear ImGui checkout.

```sh
cmake -S tests/host -B build/host -DCMAKE_BUILD_TYPE=Release \
  -DIMGUI_DIR=/absolute/path/to/imgui
cmake --build build/host --config Release
cmake --install build/host --config Release --prefix "$PWD/build/adapter-prefix"
```

In another project, configure with `-DCMAKE_PREFIX_PATH=/absolute/path/to/adapter-prefix` and supply the host target before discovery.

```cmake
set(LUCIDE_IMGUI_TARGET my_imgui)
find_package(Lucide 0.1 CONFIG REQUIRED COMPONENTS ImGui)
target_link_libraries(my_app PRIVATE Lucide::ImGui)
```

- With no components, `find_package` imports Core alone.
- A required ImGui component needs both an adapter installation and a host target. An unsuccessful quiet probe leaves the caller free to provide Lucide from source.
- Use `find_package(Lucide 0.1 CONFIG REQUIRED OPTIONAL_COMPONENTS ImGui)` and test `Lucide_ImGui_FOUND` for a Core fallback. To use the source adapter instead, probe **required** `COMPONENTS ImGui` with `QUIET` before importing Core.
- Repeated successful requests reuse the first host. A different Dear ImGui target requires a separate build.

## Share Dear ImGui with ImGida

ImGida requires Dear ImGui 1.92.7 or newer. Both libraries can share a custom target.

```cmake
set(IMGIDA_IMGUI_TARGET my_imgui)
set(LUCIDE_IMGUI_TARGET my_imgui)
set(LUCIDE_BUILD_IMGUI ON)
add_subdirectory(extern/lucide-cpp EXCLUDE_FROM_ALL)
add_subdirectory(extern/ImGida EXCLUDE_FROM_ALL)
target_link_libraries(my_app PRIVATE ImGida::ImGida Lucide::ImGui)
```

For installed libraries keep the two target settings and the link line. Replace the build option and subdirectories with these calls.

```cmake
find_package(Lucide 0.1 CONFIG REQUIRED COMPONENTS ImGui)
find_package(ImGida CONFIG REQUIRED)
```

See the [button example](../README.md#imgida) and [headless integration test](../tests/host/ImGida.cpp). The optional ImGida gallery can also use a checkout via `-DIMGIDA_LUCIDE_SOURCE_DIR=/absolute/path/to/lucide-cpp`.

## Offline builds

Use the headers, a local subdirectory, or an installed prefix. To redirect the [FetchContent example](../README.md#fetchcontent) to a local copy, configure the host with `-DFETCHCONTENT_SOURCE_DIR_LUCIDE=/absolute/path/to/lucide-cpp`. Provide Dear ImGui locally when needed. The library and presets never fetch dependencies.

Only explicit CI and regeneration commands need download access. The [CI test driver](../.github/scripts/ci/build.py) verifies pinned Dear ImGui archives for 1.90 and 1.92.7. Set `IMGUI_DIR` to the matching extracted directory to run it offline. The [generator tests](../.github/scripts/ci/generator.py) accept a local copy of the pinned npm archive.
