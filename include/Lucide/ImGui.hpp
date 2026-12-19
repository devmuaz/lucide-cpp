#pragma once

#include <Lucide/Icon.hpp>
#include <imgui.h>
#include <optional>

namespace Lucide::ImGui {

    // Add a mesh to the draw list at screen coordinates. The caller handles layout and clipping.
    void AddIcon(ImDrawList& draw, ImVec2 center, float diameter, ImU32 foreground, const Lucide::Icon& icon);

    // Reserve a square in the current window and use its text color by default.
    void Icon(const Lucide::Icon& icon, float diameter = 16.0f, std::optional<ImU32> color = {});

    // Bind a mesh to a callback for use with an ImGui draw list.
    template <const Lucide::Icon& Glyph>
    void Icon(ImDrawList& draw, ImVec2 center, float diameter, ImU32 foreground) {
        AddIcon(draw, center, diameter, foreground, Glyph);
    }

} // namespace Lucide::ImGui
