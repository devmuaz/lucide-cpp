# Using Lucide C++

[Choose an installation method](../README.md#install-with-cmake) or put the repository's `include/` directory on the compiler's search path. Core uses C++20 and the standard library.

## Choose a header

| Include                     | Available names                                      |
| --------------------------- | ---------------------------------------------------- |
| `<Lucide/Icon.hpp>`         | `Lucide::Vertex` and `Lucide::Icon`                  |
| `<Lucide/Icons/Camera.hpp>` | `Lucide::Camera`, a constant mesh                    |
| `<Lucide/All.hpp>`          | All 1,544 Core meshes                                |
| `<Lucide/ImGui.hpp>`        | Dear ImGui helpers and the callback template         |
| `<Lucide/ImGui/Camera.hpp>` | The Camera mesh and `Lucide::ImGui::Camera` callback |
| `<Lucide/Version.hpp>`      | C++ library version constants                        |

Browse [individual icon headers](../include/Lucide/Icons) to find the exact C++ name. Only include the icons your translation unit uses to minimize compile time.

## Draw with your own renderer

An `Icon` is a non-owning view. Generated meshes have static storage. If you supply custom data, keep the underlying arrays alive and provide valid indices and contours.

The example sends screen-space triangles to a function accepting three points. The origin is the top-left corner and positive Y points down. Adapt the output coordinates if your renderer uses a different convention.

```cpp
#include <Lucide/Icons/Download.hpp>
#include <cstddef>

struct Point {
    float x, y;
};

template <class DrawTriangle>
void DrawMesh(const Lucide::Icon& icon, Point origin, float size, DrawTriangle draw) {
    const float scale = size * Lucide::Vertex::unit / icon.viewBoxSize;
    auto point = [&](std::size_t i) {
        const auto& v = icon.vertices[icon.triangles[i]];
        return Point{origin.x + v.x * scale, origin.y + v.y * scale};
    };
    for (std::size_t i = 0; i < icon.triangles.size(); i += 3)
        draw(point(i), point(i + 1), point(i + 2));
}
```

For example, call `DrawMesh(Lucide::Download, {8, 8}, 20, drawTriangle)`. An indexed renderer can transform each vertex once and reuse the 16-bit indices directly.

Coordinates and contour normals use 256 units per SVG unit. Multiply `x`, `y`, `nx` and `ny` by `Lucide::Vertex::unit` to decode them. The view box is 24 × 24. For an antialiased fringe, walk each contour from the previous exclusive end (initially zero) to the next value in `contourEnds` and close it back to its first vertex. See the [adapter](../src/ImGui.cpp) for an implementation.

## Draw in Dear ImGui

Link [the adapter](DEPENDENCIES.md#one-dear-imgui-target) and call the helpers between `ImGui::Begin` and `ImGui::End`.

```cpp
#include <Lucide/ImGui/Camera.hpp>

void CameraTools() {
    Lucide::ImGui::Icon(Lucide::Camera);
    const ImU32 blue = IM_COL32(50, 110, 230, 255);
    Lucide::ImGui::Icon(Lucide::Camera, 20, blue);

    auto& draw = *ImGui::GetWindowDrawList();
    Lucide::ImGui::AddIcon(draw, {120, 80}, 24, blue, Lucide::Camera);
    Lucide::ImGui::Camera(draw, {152, 80}, 24, blue);
}
```

- `Icon` reserves a square, defaults to 16 pixels and uses the current text color. A supplied color still respects style alpha.
- `AddIcon` and the callback take a screen-space center, diameter and final packed color. They emit geometry without advancing the cursor. The caller manages placement and clipping.
- The callback type is `void (*)(ImDrawList&, ImVec2, float, ImU32)`. Pass it directly to [ImGida buttons and DrawIcon](../README.md#imgida). For a custom mesh with static storage, use `&Lucide::ImGui::Icon<myMesh>`.
