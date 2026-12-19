#include <Lucide/ImGui/Download.hpp>

// Submit once per frame in an existing Dear ImGui window.
void DrawDownloadLabel() {
    Lucide::ImGui::Icon(Lucide::Download, 18.0f);
    ImGui::SameLine();
    ImGui::TextUnformatted("Download");
}
