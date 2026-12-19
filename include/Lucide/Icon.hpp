#pragma once

#include <cstdint>
#include <span>

namespace Lucide {

    // Fixed point, with 256 units per coordinate or unit of contour normal.
    struct Vertex {
        std::int16_t x, y, nx, ny;
        static constexpr float unit = 1.0f / 256.0f;
    };

    // Non-owning view of a square mesh. Generated icons have static storage.
    // Every triple indexes one triangle. Each contour end is exclusive.
    struct Icon {
        std::span<const Vertex> vertices;
        std::span<const std::uint16_t> triangles;
        std::span<const std::uint16_t> contourEnds;
        float viewBoxSize = 24.0f;
    };

} // namespace Lucide
