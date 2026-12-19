#include <Lucide/Icons/Download.hpp>
#include <cstdio>

int main() {
    constexpr auto icon = Lucide::Download;
    std::printf(
        "Download has %zu vertices and %zu triangles.\n", icon.vertices.size(), icon.triangles.size() / 3
    );

    // Convert the first vertex to a 32 by 32 square with a top-left origin.
    constexpr auto point = icon.vertices.front();
    constexpr float scale = Lucide::Vertex::unit * 32.0f / icon.viewBoxSize;
    std::printf("First point (%g, %g)\n", point.x * scale, point.y * scale);
}
