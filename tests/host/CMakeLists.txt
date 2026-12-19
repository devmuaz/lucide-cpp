cmake_minimum_required(VERSION 3.24)
project(LucideHost LANGUAGES CXX)
enable_testing()

set(IMGUI_DIR "" CACHE PATH "Dear ImGui 1.90+ source directory")
option(USE_INSTALLED_LUCIDE "Test an installed Lucide package" OFF)
if(NOT EXISTS "${IMGUI_DIR}/imgui.cpp")
    message(FATAL_ERROR "Set IMGUI_DIR to a Dear ImGui source checkout")
endif()
add_library(host_imgui STATIC
    "${IMGUI_DIR}/imgui.cpp" "${IMGUI_DIR}/imgui_draw.cpp"
    "${IMGUI_DIR}/imgui_tables.cpp" "${IMGUI_DIR}/imgui_widgets.cpp")
target_include_directories(host_imgui PUBLIC "${IMGUI_DIR}")
target_compile_features(host_imgui PUBLIC cxx_std_20)
set(LUCIDE_IMGUI_TARGET host_imgui)

if(USE_INSTALLED_LUCIDE)
    find_package(Lucide CONFIG REQUIRED COMPONENTS ImGui)
else()
    set(LUCIDE_BUILD_IMGUI ON)
    set(LUCIDE_BUILD_TESTS ON)
    set(LUCIDE_BUILD_EXAMPLES ON)
    add_subdirectory(../.. lucide)
endif()

add_executable(LucideHost main.cpp)
target_link_libraries(LucideHost PRIVATE Lucide::ImGui)
add_test(NAME Lucide.Host COMMAND LucideHost)
