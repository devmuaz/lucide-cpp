// Generated from lucide-static 0.468.0. See Lucide-ISC.txt and Feather-MIT.txt.
#pragma once

#include <Lucide/Icon.hpp>

namespace Lucide {
    namespace detail::SlashData {
        inline constexpr Vertex vertices[] = {
            {275, 5534, -241, -100}, {331, 5451, -198, -164}, {5451, 331, -164, -198},
            {5534, 275, -100, -241}, {5632, 256, 0, -261}, {5730, 275, 100, -241}, {5813, 331, 184, -184},
            {5869, 414, 241, -100}, {5888, 512, 261, 0}, {5869, 610, 241, 100}, {5813, 693, 198, 164},
            {693, 5813, 164, 198}, {610, 5869, 100, 241}, {512, 5888, 0, 261}, {414, 5869, -100, 241},
            {331, 5813, -184, 184}, {275, 5730, -241, 100}, {256, 5632, -261, 0},
        };
        inline constexpr std::uint16_t triangles[] = {
            16, 17, 15, 14, 15, 13, 12, 13, 11, 6, 10, 2, 8, 9, 10, 6, 7, 8, 4, 5, 6, 2, 3, 4, 0, 1, 17, 15,
            17, 1, 1, 11, 15, 6, 8, 10, 2, 4, 6, 13, 15, 11, 11, 2, 10, 2, 11, 1,
        };
        inline constexpr std::uint16_t contours[] = { 18 };
    } // namespace detail::SlashData

    inline constexpr Icon Slash{
        detail::SlashData::vertices, detail::SlashData::triangles, detail::SlashData::contours
    };
} // namespace Lucide
