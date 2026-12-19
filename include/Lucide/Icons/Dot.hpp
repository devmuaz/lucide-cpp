// Generated from lucide-static 0.468.0. See Lucide-ISC.txt and Feather-MIT.txt.
#pragma once

#include <Lucide/Icon.hpp>

namespace Lucide {
    namespace detail::DotData {
        inline constexpr Vertex vertices[] = {
            {3571, 2902, 239, -104}, {3605, 3048, 256, -29}, {3605, 3148, 256, 29}, {3571, 3294, 239, 104},
            {3460, 3460, 185, 185}, {3294, 3571, 100, 241}, {3098, 3610, 0, 261}, {2902, 3571, -100, 241},
            {2736, 3460, -185, 185}, {2625, 3294, -241, 100}, {2586, 3098, -261, 0},
            {2625, 2902, -241, -100}, {2736, 2736, -185, -185}, {2902, 2625, -100, -241},
            {3098, 2586, 0, -261}, {3294, 2625, 100, -241}, {3460, 2736, 185, -185}, {3098, 3093, 256, 618},
            {3098, 3103, 256, -618}, {3103, 3098, -362, 0},
        };
        inline constexpr std::uint16_t triangles[] = {
            15, 16, 17, 17, 14, 15, 13, 14, 17, 10, 11, 17, 9, 10, 18, 6, 18, 5, 5, 18, 4, 2, 3, 19, 1, 2,
            19, 16, 0, 19, 19, 17, 16, 13, 17, 12, 12, 17, 11, 7, 18, 6, 3, 4, 19, 1, 19, 0, 17, 18, 10, 8,
            18, 7, 18, 19, 4, 9, 18, 8,
        };
        inline constexpr std::uint16_t contours[] = { 17, 20 };
    } // namespace detail::DotData

    inline constexpr Icon Dot{
        detail::DotData::vertices, detail::DotData::triangles, detail::DotData::contours
    };
} // namespace Lucide
