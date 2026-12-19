// Generated from lucide-static 0.468.0. See Lucide-ISC.txt and Feather-MIT.txt.
#pragma once

#include <Lucide/Icon.hpp>

namespace Lucide {
    namespace detail::SignalZeroData {
        inline constexpr Vertex vertices[] = {
            {613, 5357, 100, 241}, {515, 5376, 1, 261}, {414, 5357, -99, 242}, {331, 5301, -184, 184},
            {275, 5218, -241, 100}, {256, 5120, -261, 0}, {275, 5022, -241, -100}, {331, 4939, -184, -184},
            {414, 4883, -100, -241}, {512, 4864, -1, -261}, {613, 4883, 99, -242}, {696, 4939, 185, -184},
            {751, 5022, 241, -100}, {771, 5120, 261, 0}, {751, 5218, 241, 100}, {696, 5301, 185, 184},
        };
        inline constexpr std::uint16_t triangles[] = {
            14, 15, 1, 12, 13, 14, 10, 11, 9, 8, 9, 7, 6, 7, 5, 4, 5, 3, 2, 3, 1, 0, 1, 15, 9, 12, 1, 12, 9,
            11, 7, 3, 5, 1, 3, 9, 7, 9, 3, 14, 1, 12,
        };
        inline constexpr std::uint16_t contours[] = { 16 };
    } // namespace detail::SignalZeroData

    inline constexpr Icon SignalZero{
        detail::SignalZeroData::vertices, detail::SignalZeroData::triangles, detail::SignalZeroData::contours
    };
} // namespace Lucide
