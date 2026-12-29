cmake_minimum_required(VERSION 3.24)
include(cmake/Version.cmake)
lucide_resolve_version("${CMAKE_CURRENT_SOURCE_DIR}")
project(Lucide VERSION ${Lucide_VERSION_NUMBER} LANGUAGES CXX)

include(GNUInstallDirs)
include(CMakePackageConfigHelpers)

option(LUCIDE_BUILD_IMGUI "Build the optional Dear ImGui adapter" OFF)
option(LUCIDE_BUILD_TESTS "Check all generated meshes and enabled adapters" OFF)
option(LUCIDE_ENABLE_WARNINGS "Enable extra warnings for Lucide sources" OFF)
option(LUCIDE_ENABLE_TOOLS "Add Lucide formatting and static analysis targets" OFF)
option(LUCIDE_ENABLE_SANITIZERS "Enable AddressSanitizer and UndefinedBehaviorSanitizer" OFF)
set(LUCIDE_IMGUI_TARGET "imgui::imgui" CACHE STRING "Host Dear ImGui target")

# Direct includes have a fallback version. CMake consumers see the resolved version first.
set(lucide_generated "${CMAKE_CURRENT_BINARY_DIR}/generated")
configure_file(cmake/Version.hpp.in "${lucide_generated}/Lucide/Version.hpp" @ONLY)

add_library(LucideCore INTERFACE)
add_library(Lucide::Core ALIAS LucideCore)
set_target_properties(LucideCore PROPERTIES EXPORT_NAME Core)
target_compile_features(LucideCore INTERFACE cxx_std_20)
target_include_directories(LucideCore INTERFACE
    "$<BUILD_INTERFACE:${lucide_generated}>"
    "$<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>"
    "$<INSTALL_INTERFACE:${CMAKE_INSTALL_INCLUDEDIR}>")

set(lucide_cmake_dir "${CMAKE_INSTALL_LIBDIR}/cmake/Lucide")
set(lucide_headers "${CMAKE_INSTALL_INCLUDEDIR}/Lucide")
install(TARGETS LucideCore EXPORT LucideCoreTargets)
install(FILES include/Lucide/Icon.hpp include/Lucide/All.hpp
    "${lucide_generated}/Lucide/Version.hpp" DESTINATION "${lucide_headers}")
install(DIRECTORY include/Lucide/Icons DESTINATION "${lucide_headers}")
install(EXPORT LucideCoreTargets NAMESPACE Lucide:: DESTINATION "${lucide_cmake_dir}")
install(FILES LICENSE licenses/Lucide-ISC.txt licenses/Feather-MIT.txt
    DESTINATION "${CMAKE_INSTALL_DATADIR}/licenses/Lucide")

set(lucide_targets)
if(LUCIDE_BUILD_IMGUI)
    if(NOT TARGET "${LUCIDE_IMGUI_TARGET}")
        message(FATAL_ERROR "Define ${LUCIDE_IMGUI_TARGET} before adding Lucide, or set LUCIDE_IMGUI_TARGET to your Dear ImGui target.")
    endif()
    add_library(LucideImGui STATIC src/ImGui.cpp)
    add_library(Lucide::ImGui ALIAS LucideImGui)
    list(APPEND lucide_targets LucideImGui)
    set_target_properties(LucideImGui PROPERTIES EXPORT_NAME ImGui POSITION_INDEPENDENT_CODE ON)
    target_link_libraries(LucideImGui PUBLIC LucideCore "$<BUILD_INTERFACE:${LUCIDE_IMGUI_TARGET}>")
    install(TARGETS LucideImGui EXPORT LucideImGuiTargets ARCHIVE DESTINATION "${CMAKE_INSTALL_LIBDIR}")
    install(FILES include/Lucide/ImGui.hpp DESTINATION "${lucide_headers}")
    install(DIRECTORY include/Lucide/ImGui DESTINATION "${lucide_headers}")
    install(EXPORT LucideImGuiTargets NAMESPACE Lucide:: DESTINATION "${lucide_cmake_dir}")
endif()

configure_package_config_file(cmake/LucideConfig.cmake.in
    "${CMAKE_CURRENT_BINARY_DIR}/LucideConfig.cmake" INSTALL_DESTINATION "${lucide_cmake_dir}")
set(lucide_version_options)
if(NOT LUCIDE_BUILD_IMGUI)
    list(APPEND lucide_version_options ARCH_INDEPENDENT)
endif()
write_basic_package_version_file("${CMAKE_CURRENT_BINARY_DIR}/LucideConfigVersion.cmake"
    VERSION "${PROJECT_VERSION}" COMPATIBILITY SameMinorVersion ${lucide_version_options})
install(FILES "${CMAKE_CURRENT_BINARY_DIR}/LucideConfig.cmake"
    "${CMAKE_CURRENT_BINARY_DIR}/LucideConfigVersion.cmake" DESTINATION "${lucide_cmake_dir}")

if(LUCIDE_BUILD_TESTS)
    enable_testing()
    add_subdirectory(tests)
    list(APPEND lucide_targets LucideCoreTests)
    if(LUCIDE_BUILD_IMGUI)
        list(APPEND lucide_targets LucideImGuiTests)
    endif()
endif()

# Never apply development options to the interface library or to host targets.
if(LUCIDE_ENABLE_WARNINGS)
    foreach(target IN LISTS lucide_targets)
        if(MSVC OR CMAKE_CXX_COMPILER_FRONTEND_VARIANT STREQUAL "MSVC")
            target_compile_options(${target} PRIVATE /W4)
        elseif(CMAKE_CXX_COMPILER_ID MATCHES "^(AppleClang|Clang|GNU)$")
            target_compile_options(${target} PRIVATE -Wall -Wextra -Wpedantic)
        endif()
    endforeach()
endif()
if(LUCIDE_ENABLE_SANITIZERS)
    include(cmake/Sanitizers.cmake)
endif()
if(LUCIDE_ENABLE_TOOLS)
    include(cmake/QualityTargets.cmake)
endif()
