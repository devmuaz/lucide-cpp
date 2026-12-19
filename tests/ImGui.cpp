#include "Callbacks.inc"

#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>

namespace {
    using Callback = void (*)(ImDrawList&, ImVec2, float, ImU32);
    struct Entry {
        Callback draw;
        const Lucide::Icon* icon;
    };
    constexpr Entry catalog[] = {
#define LUCIDE_TEST_ICON(name) {Lucide::ImGui::name, &Lucide::name},
#include "Catalog.inc"
#undef LUCIDE_TEST_ICON
    };

    void check(bool ok, const char* what) {
        if (!ok) {
            std::fprintf(stderr, "Failed: %s\n", what);
            std::exit(1);
        }
    }
} // namespace

int main() {
    ImGui::CreateContext();
    auto& io = ImGui::GetIO();
    io.IniFilename = nullptr;
    io.DisplaySize = {320, 240};
    io.BackendFlags |= ImGuiBackendFlags_RendererHasVtxOffset;
    io.Fonts->Build();
    // ImTextureID defaults to a pointer in older releases and an integer in newer ones.
    const auto atlas = ImTextureID(std::uintptr_t{1});
    const auto other = ImTextureID(std::uintptr_t{2});
    io.Fonts->SetTexID(atlas);
    ImGui::NewFrame();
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
            const auto first = static_cast<unsigned>(draw.VtxBuffer.Size);
            const int offset = draw.IdxBuffer.Size;
            item.draw(draw, {24, 24}, 24, ink);
            const auto count = item.icon->vertices.size();
            check(draw.VtxBuffer.Size == first + count * (aa ? 2 : 1), "vertex count");
            check(
                draw.IdxBuffer.Size == offset + item.icon->triangles.size() + (aa ? 6 * count : 0),
                "index count"
            );
            check(draw.VtxBuffer[first].col == ink, "tint and alpha");
            if (aa)
                check((draw.VtxBuffer[first + 1].col & IM_COL32_A_MASK) == 0, "transparent fringe");
            const auto base = draw.CmdBuffer.back().VtxOffset;
            for (int i = offset; i < draw.IdxBuffer.Size; ++i) {
                const auto index = base + draw.IdxBuffer[i];
                check(index >= first && index < static_cast<unsigned>(draw.VtxBuffer.Size), "index rollover");
            }
        }
    }
    draw.Flags = original;
    ImGui::End();
    ImGui::Render();
    ImGui::DestroyContext();
}
