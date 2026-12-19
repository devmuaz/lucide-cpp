// Generated from lucide-static 0.468.0. See Lucide-ISC.txt and Feather-MIT.txt.
#pragma once

#include <Lucide/Icon.hpp>

namespace Lucide {
    namespace detail::WifiZeroData {
        inline constexpr Vertex vertices[] = {
            {3173, 5357, 100, 241}, {3075, 5376, 1, 261}, {2974, 5357, -99, 242}, {2891, 5301, -184, 184},
            {2835, 5218, -241, 100}, {2816, 5120, -261, 0}, {2835, 5022, -241, -100},
            {2891, 4939, -184, -184}, {2974, 4883, -100, -241}, {3072, 4864, -1, -261},
            {3173, 4883, 99, -242}, {3256, 4939, 185, -184}, {3311, 5022, 241, -100}, {3331, 5120, 261, 0},
            {3311, 5218, 241, 100}, {3256, 5301, 185, 184},
        };
        inline constexpr std::uint16_t triangles[] = {
            14, 15, 1, 12, 13, 14, 10, 11, 9, 8, 9, 7, 6, 7, 5, 4, 5, 3, 2, 3, 1, 0, 1, 15, 9, 12, 1, 12, 9,
            11, 7, 3, 5, 1, 3, 9, 7, 9, 3, 14, 1, 12,
        };
        inline constexpr std::uint16_t contours[] = { 16 };
    } // namespace detail::WifiZeroData

    inline constexpr Icon WifiZero{
        detail::WifiZeroData::vertices, detail::WifiZeroData::triangles, detail::WifiZeroData::contours
    };
} // namespace Lucide
