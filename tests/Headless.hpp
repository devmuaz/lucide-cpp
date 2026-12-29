#pragma once

#include <imgui.h>
#include <cstdint>

namespace Tests {

    // Simulate a renderer with a single uploaded font atlas, without a window or graphics API.
    inline ImTextureID BeginFrame() {
        IMGUI_CHECKVERSION();
        ImGui::CreateContext();
        auto& io = ImGui::GetIO();
        io.IniFilename = nullptr;
        io.DisplaySize = {480, 320};
        io.BackendFlags |= ImGuiBackendFlags_RendererHasVtxOffset;
        const auto atlas = ImTextureID(std::uintptr_t{1});
#if IMGUI_VERSION_NUM >= 19200
        io.BackendFlags |= ImGuiBackendFlags_RendererHasTextures;
        ImGui::NewFrame();
        io.Fonts->TexData->SetTexID(atlas);
        io.Fonts->TexData->SetStatus(ImTextureStatus_OK);
#else
        io.Fonts->Build();
        io.Fonts->SetTexID(atlas);
        ImGui::NewFrame();
#endif
        return atlas;
    }

} // namespace Tests
