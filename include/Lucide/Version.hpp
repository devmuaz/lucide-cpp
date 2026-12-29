#pragma once

#include <string_view>

namespace Lucide {

    /// Compile-time version of the C++ library, independent of lucide-static.
    inline constexpr int VersionMajor = 0;
    inline constexpr int VersionMinor = 1;
    inline constexpr int VersionPatch = 0;
    inline constexpr std::string_view Version = "0.1.0";

} // namespace Lucide
