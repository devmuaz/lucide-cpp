#include <Lucide/ImGui.hpp>
#include <algorithm>
#include <cmath>

#if IMGUI_VERSION_NUM < 19000
#error Lucide::ImGui requires Dear ImGui 1.90 or newer
#endif

namespace Lucide::ImGui {

    void AddIcon(
        ImDrawList& draw,
        ImVec2 center,
        float diameter,
        ImU32 foreground,
        const Lucide::Icon& icon
    ) {
        const auto& [vertices, triangles, contourEnds, viewBoxSize] = icon;
        if (!(diameter > 0) || !std::isfinite(diameter) || !(foreground & IM_COL32_A_MASK) ||
            vertices.empty() || triangles.empty() || !(viewBoxSize > 0))
            return;

        constexpr float unit = Vertex::unit;
        const float scale = diameter / viewBoxSize;
        const ImVec2 origin{center.x - diameter / 2, center.y - diameter / 2};
        const bool aa = (draw.Flags & ImDrawListFlags_AntiAliasedFill) != 0;
        const int stride = aa ? 2 : 1;
        const int count = static_cast<int>(vertices.size());
        // Use the active font's atlas so the texture matches GetFontTexUvWhitePixel().
#if IMGUI_VERSION_NUM >= 19250
        draw.PushTexture(::ImGui::GetFont()->OwnerAtlas->TexRef);
#elif IMGUI_VERSION_NUM >= 19200
        draw.PushTexture(::ImGui::GetFont()->ContainerAtlas->TexRef);
#else
        draw.PushTextureID(::ImGui::GetFont()->ContainerAtlas->TexID);
#endif
        const unsigned firstVertex = static_cast<unsigned>(draw.VtxBuffer.Size);
        draw.PrimReserve(static_cast<int>(triangles.size()) + (aa ? 6 * count : 0), stride * count);
        // PrimReserve may start a new draw command when the 16-bit index range is exhausted.
        const unsigned base = firstVertex - draw.CmdBuffer.back().VtxOffset;
        const ImVec2 uv = ::ImGui::GetFontTexUvWhitePixel();
        // One physical pixel of edge coverage, limited by the scaled stroke radius.
        const ImVec2 density = ::ImGui::GetIO().DisplayFramebufferScale;
        const ImVec2 fringe{std::min(0.5f / std::max(0.01f, density.x), scale * 0.8f),
                            std::min(0.5f / std::max(0.01f, density.y), scale * 0.8f)};
        for (const auto& v : vertices) {
            const ImVec2 p{origin.x + v.x * unit * scale, origin.y + v.y * unit * scale};
            if (aa) {
                const ImVec2 offset{v.nx * unit * fringe.x, v.ny * unit * fringe.y};
                draw.PrimWriteVtx({p.x - offset.x, p.y - offset.y}, uv, foreground);
                draw.PrimWriteVtx({p.x + offset.x, p.y + offset.y}, uv, foreground & ~IM_COL32_A_MASK);
            } else {
                draw.PrimWriteVtx(p, uv, foreground);
            }
        }
        for (const auto index : triangles)
            draw.PrimWriteIdx(static_cast<ImDrawIdx>(base + stride * index));

        if (aa) {
            unsigned start = 0;
            for (const unsigned end : contourEnds) {
                unsigned previous = end - 1;
                for (unsigned i = start; i < end; ++i) {
                    const unsigned a = base + previous * 2, b = base + i * 2;
                    draw.PrimWriteIdx(static_cast<ImDrawIdx>(a));
                    draw.PrimWriteIdx(static_cast<ImDrawIdx>(a + 1));
                    draw.PrimWriteIdx(static_cast<ImDrawIdx>(b));
                    draw.PrimWriteIdx(static_cast<ImDrawIdx>(a + 1));
                    draw.PrimWriteIdx(static_cast<ImDrawIdx>(b + 1));
                    draw.PrimWriteIdx(static_cast<ImDrawIdx>(b));
                    previous = i;
                }
                start = end;
            }
        }
#if IMGUI_VERSION_NUM >= 19200
        draw.PopTexture();
#else
        draw.PopTextureID();
#endif
    }

    void Icon(const Lucide::Icon& icon, float diameter, std::optional<ImU32> color) {
        if (!(diameter > 0) || !std::isfinite(diameter))
            return;
        ::ImGui::Dummy({diameter, diameter});
        if (::ImGui::IsItemVisible()) {
            const auto pos = ::ImGui::GetItemRectMin();
            const auto tint = color ? ::ImGui::GetColorU32(*color) : ::ImGui::GetColorU32(ImGuiCol_Text);
            AddIcon(
                *::ImGui::GetWindowDrawList(), {pos.x + diameter / 2, pos.y + diameter / 2}, diameter, tint,
                icon
            );
        }
    }

} // namespace Lucide::ImGui
