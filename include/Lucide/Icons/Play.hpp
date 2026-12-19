// Generated from lucide-static 0.468.0. See Lucide-ISC.txt and Feather-MIT.txt.
#pragma once

#include <Lucide/Icon.hpp>

namespace Lucide {
    namespace detail::PlayData {
        inline constexpr Vertex vertices[] = {
            {1280, 5376, -256, 25}, {1280, 768, -256, -25}, {1299, 671, -244, -86}, {1322, 627, -215, -142},
            {1354, 588, -175, -191}, {1436, 532, -102, -240}, {1533, 512, -3, -261}, {1630, 530, 85, -245},
            {1674, 553, 129, -222}, {5258, 2857, 148, -209}, {5298, 2888, 188, -178},
            {5356, 2972, 241, -102}, {5376, 3072, 261, 0}, {5356, 3172, 241, 102}, {5298, 3256, 188, 178},
            {5258, 3287, 148, 209}, {1674, 5591, 129, 222}, {1630, 5614, 85, 245}, {1533, 5632, -3, 261},
            {1436, 5612, -102, 240}, {1354, 5556, -186, 183}, {1299, 5473, -241, 99}, {4647, 3072, -473, 0},
            {1792, 1237, 256, 469}, {1792, 4907, 256, -469},
        };
        inline constexpr std::uint16_t triangles[] = {
            20, 21, 0, 18, 19, 20, 16, 17, 18, 23, 24, 0, 14, 15, 13, 12, 13, 15, 10, 11, 9, 4, 8, 1, 6, 7,
            8, 4, 5, 6, 2, 3, 4, 0, 1, 23, 18, 20, 16, 24, 16, 0, 16, 24, 15, 12, 15, 9, 12, 9, 11, 4, 6, 8,
            2, 4, 1, 0, 16, 20, 22, 15, 24, 9, 23, 8, 23, 1, 8, 22, 9, 15, 23, 9, 22,
        };
        inline constexpr std::uint16_t contours[] = { 22, 25 };
    } // namespace detail::PlayData

    inline constexpr Icon Play{
        detail::PlayData::vertices, detail::PlayData::triangles, detail::PlayData::contours
    };
} // namespace Lucide
