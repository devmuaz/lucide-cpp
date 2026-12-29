#include <Lucide/All.hpp>
#include <cstdint>
#include <cstdio>

namespace {
    bool valid(const Lucide::Icon& icon) {
        if (icon.viewBoxSize != 24 || icon.vertices.empty() || icon.triangles.empty() ||
            icon.triangles.size() % 3 != 0 || icon.contourEnds.empty())
            return false;
        unsigned start = 0;
        for (auto end : icon.contourEnds) {
            if (end < start + 3 || end > icon.vertices.size())
                return false;
            start = end;
        }
        if (start != icon.vertices.size())
            return false;
        for (auto index : icon.triangles)
            if (index >= icon.vertices.size())
                return false;
        // The generator emits nondegenerate triangles with consistent winding.
        for (std::size_t i = 0; i < icon.triangles.size(); i += 3) {
            const auto& a = icon.vertices[icon.triangles[i]];
            const auto& b = icon.vertices[icon.triangles[i + 1]];
            const auto& c = icon.vertices[icon.triangles[i + 2]];
            const std::int64_t dx = b.x - a.x, dy = b.y - a.y;
            if (dx * (c.y - a.y) <= dy * (c.x - a.x))
                return false;
        }
        return true;
    }
    struct Entry {
        const char* name;
        const Lucide::Icon* icon;
    };
    constexpr Entry catalog[] = {
#define LUCIDE_TEST_ICON(name) {#name, &Lucide::name},
#include "Catalog.inc"
#undef LUCIDE_TEST_ICON
    };
} // namespace

int main() {
    for (const auto& entry : catalog) {
        if (!valid(*entry.icon)) {
            std::fprintf(stderr, "Invalid icon %s\n", entry.name);
            return 1;
        }
    }
}
