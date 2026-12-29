#include <ImGida/Button.hpp>
#include <Lucide/ImGui/Download.hpp>
#include "../Headless.hpp"

int main() {
    Tests::BeginFrame();
    ImGui::SetNextWindowSize({320, 220});
    ImGui::Begin("ImGida");
    auto& draw = *ImGui::GetWindowDrawList();
    const int stride = (draw.Flags & ImDrawListFlags_AntiAliasedFill) ? 2 : 1;
    const int expected = static_cast<int>(Lucide::Download.vertices.size()) * stride;
    const int before = draw.VtxBuffer.Size;
    ImGida::DrawIcon(Lucide::ImGui::Download, 20);
    const int icon = draw.VtxBuffer.Size - before;
    const bool layout = ImGui::GetItemRectSize().x == 20 && ImGui::GetItemRectSize().y == 20;

    // Compare otherwise identical buttons so background and text alone cannot pass the test.
    const int start = draw.VtxBuffer.Size;
    (void)ImGida::Button("plain", "Download", {.width = 180});
    const int middle = draw.VtxBuffer.Size;
    (void)ImGida::Button("icon", "Download", {.width = 180, .icon = Lucide::ImGui::Download});
    const int extra = (draw.VtxBuffer.Size - middle) - (middle - start);
    ImGui::End();
    ImGui::Render();
    ImGui::DestroyContext();
    return layout && icon == expected && extra == expected ? 0 : 1;
}
