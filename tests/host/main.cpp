#include <Lucide/ImGui/Camera.hpp>
#include "../Headless.hpp"

int main() {
    Tests::BeginFrame();
    ImGui::SetNextWindowSize({320, 220});
    ImGui::Begin("Consumer");
    auto& draw = *ImGui::GetWindowDrawList();
    const int before = draw.VtxBuffer.Size;
    Lucide::ImGui::Icon(Lucide::Camera);
    const int after = draw.VtxBuffer.Size;
    Lucide::ImGui::Camera(draw, {100, 100}, 16.0f, ImGui::GetColorU32(ImGuiCol_Text));
    const bool ok = after > before && draw.VtxBuffer.Size > after;
    ImGui::End();
    ImGui::Render();
    ImGui::DestroyContext();
    return ok ? 0 : 1;
}
