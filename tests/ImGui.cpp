#include "Callbacks.inc"
#include "Headless.hpp"

#include <cstdint>
#include <cstdio>
#include <cstdlib>

namespace {
    using Callback = void (*)(ImDrawList&, ImVec2, float, ImU32);
    struct Entry {
        const char* name;
        Callback draw;
        const Lucide::Icon* icon;
    };
    constexpr Entry catalog[] = {
#define LUCIDE_TEST_ICON(name) {#name, Lucide::ImGui::name, &Lucide::name},
#include "Catalog.inc"
#undef LUCIDE_TEST_ICON
    };

    void check(bool ok, const char* what, const char* icon = "Download") {
        if (!ok) {
            std::fprintf(stderr, "%s failed: %s\n", icon, what);
            std::exit(1);
        }
    }
} // namespace

int main() {
    const auto atlas = Tests::BeginFrame();
    const auto other = ImTextureID(std::uintptr_t{2});
    ImGui::SetNextWindowSize({240, 160});
    ImGui::Begin("Test");
    Lucide::ImGui::Icon(Lucide::Download, 18);
    check(ImGui::GetItemRectSize().x == 18 && ImGui::GetItemRectSize().y == 18, "icon layout");
    auto& draw = *ImGui::GetWindowDrawList();
    const auto original = draw.Flags;
    const auto ink = IM_COL32(12, 34, 56, 128);
    const int before = draw.VtxBuffer.Size;
    Lucide::ImGui::AddIcon(draw, {24, 24}, 0, ink, Lucide::Download);
    Lucide::ImGui::Download(draw, {24, 24}, 24, 0);
    check(before == draw.VtxBuffer.Size, "transparent or zero-size draw");

#if IMGUI_VERSION_NUM >= 19200
    draw.PushTexture(other);
#else
    draw.PushTextureID(other);
#endif
    Lucide::ImGui::Download(draw, {24, 24}, 24, ink);
    check(
        draw.CmdBuffer.Size >= 2 && draw.CmdBuffer[draw.CmdBuffer.Size - 2].GetTexID() == atlas,
        "icon uses font atlas"
    );
    check(
        draw.CmdBuffer.back().ElemCount == 0 && draw.CmdBuffer.back().GetTexID() == other,
        "icon restores caller texture"
    );
#if IMGUI_VERSION_NUM >= 19200
    draw.PopTexture();
#else
    draw.PopTextureID();
#endif

    for (bool aa : {false, true}) {
        if (aa)
            draw.Flags |= ImDrawListFlags_AntiAliasedFill;
        else
            draw.Flags &= ~ImDrawListFlags_AntiAliasedFill;
        for (const auto& item : catalog) {
            const int first = draw.VtxBuffer.Size;
            const int offset = draw.IdxBuffer.Size;
            item.draw(draw, {24, 24}, 24, ink);
            const int count = static_cast<int>(item.icon->vertices.size());
            const int indices = static_cast<int>(item.icon->triangles.size());
            check(draw.VtxBuffer.Size == first + count * (aa ? 2 : 1), "vertex count", item.name);
            check(draw.IdxBuffer.Size == offset + indices + (aa ? 6 * count : 0), "index count", item.name);
            check(draw.VtxBuffer[first].col == ink, "tint and alpha", item.name);
            if (aa) {
                check(
                    (draw.VtxBuffer[first + 1].col & IM_COL32_A_MASK) == 0, "transparent fringe", item.name
                );
            } else {
                // Equal vertex counts alone cannot tell two different icon callbacks apart.
                for (int i = 0; i < count; ++i) {
                    const auto& v = item.icon->vertices[i];
                    const auto p = draw.VtxBuffer[first + i].pos;
                    check(p.x == 12 + v.x * v.unit && p.y == 12 + v.y * v.unit, "mesh position", item.name);
                }
            }
            const auto base = draw.CmdBuffer.back().VtxOffset;
            for (int i = offset; i < draw.IdxBuffer.Size; ++i) {
                const int index = static_cast<int>(base + draw.IdxBuffer[i]);
                check(index >= first && index < draw.VtxBuffer.Size, "index rollover", item.name);
            }
        }
    }
    draw.Flags = original;
    ImGui::End();
    ImGui::Render();
    ImGui::DestroyContext();
}
