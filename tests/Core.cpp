#include <Lucide/All.hpp>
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
