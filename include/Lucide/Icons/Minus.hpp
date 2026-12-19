// Generated from lucide-static 0.468.0. See Lucide-ISC.txt and Feather-MIT.txt.
#pragma once

#include <Lucide/Icon.hpp>

namespace Lucide {
    namespace detail::MinusData {
        inline constexpr Vertex vertices[] = {
            {4962, 3309, 100, 241}, {4864, 3328, 25, 256}, {1280, 3328, -25, 256}, {1182, 3309, -100, 241},
            {1099, 3253, -184, 184}, {1043, 3170, -241, 100}, {1024, 3072, -261, 0},
            {1043, 2974, -241, -100}, {1099, 2891, -184, -184}, {1182, 2835, -100, -241},
            {1280, 2816, -25, -256}, {4864, 2816, 25, -256}, {4962, 2835, 100, -241},
            {5045, 2891, 184, -184}, {5101, 2974, 241, -100}, {5120, 3072, 261, 0}, {5101, 3170, 241, 100},
            {5045, 3253, 184, 184},
        };
        inline constexpr std::uint16_t triangles[] = {
            16, 17, 15, 14, 15, 13, 12, 13, 11, 10, 2, 8, 8, 9, 10, 6, 7, 8, 4, 5, 6, 2, 3, 4, 0, 1, 17, 15,
            17, 13, 11, 13, 1, 6, 8, 4, 2, 4, 8, 1, 13, 17, 11, 2, 10, 2, 11, 1,
        };
        inline constexpr std::uint16_t contours[] = { 18 };
    } // namespace detail::MinusData

    inline constexpr Icon Minus{
        detail::MinusData::vertices, detail::MinusData::triangles, detail::MinusData::contours
    };
} // namespace Lucide
