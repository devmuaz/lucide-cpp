// Generated from lucide-static 0.468.0. See Lucide-ISC.txt and Feather-MIT.txt.
#pragma once

#include <Lucide/Icon.hpp>

namespace Lucide {
    namespace detail::Tally1Data {
        inline constexpr Vertex vertices[] = {
            {787, 5218, -241, 100}, {768, 5120, -256, 25}, {768, 1024, -256, -25}, {787, 926, -241, -100},
            {843, 843, -184, -184}, {926, 787, -100, -241}, {1024, 768, 0, -261}, {1122, 787, 100, -241},
            {1205, 843, 184, -184}, {1261, 926, 241, -100}, {1280, 1024, 256, -25}, {1280, 5120, 256, 25},
            {1261, 5218, 241, 100}, {1205, 5301, 184, 184}, {1122, 5357, 100, 241}, {1024, 5376, 0, 261},
            {926, 5357, -100, 241}, {843, 5301, -184, 184},
        };
        inline constexpr std::uint16_t triangles[] = {
            16, 17, 15, 14, 15, 13, 12, 13, 11, 10, 2, 8, 8, 9, 10, 6, 7, 8, 4, 5, 6, 2, 3, 4, 0, 1, 17, 15,
            17, 13, 11, 13, 1, 6, 8, 4, 2, 4, 8, 1, 13, 17, 11, 2, 10, 2, 11, 1,
        };
        inline constexpr std::uint16_t contours[] = { 18 };
    } // namespace detail::Tally1Data

    inline constexpr Icon Tally1{
        detail::Tally1Data::vertices, detail::Tally1Data::triangles, detail::Tally1Data::contours
    };
} // namespace Lucide
