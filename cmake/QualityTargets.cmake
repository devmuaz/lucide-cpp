find_program(LUCIDE_CLANG_FORMAT NAMES clang-format)
if(LUCIDE_CLANG_FORMAT)
    # Select handwritten headers explicitly. The generated catalog is checked by the generator.
    file(GLOB_RECURSE sources CONFIGURE_DEPENDS "src/*.cpp" "tests/*.cpp" "tests/*.hpp")
    list(APPEND sources include/Lucide/Icon.hpp include/Lucide/ImGui.hpp include/Lucide/Version.hpp)
    add_custom_target(lucide-format-check
        COMMAND "${LUCIDE_CLANG_FORMAT}" --dry-run --Werror ${sources}
        WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}" VERBATIM)
    add_custom_target(lucide-format
        COMMAND "${LUCIDE_CLANG_FORMAT}" -i ${sources}
        WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}" VERBATIM)
else()
    message(STATUS "clang-format unavailable, skipping Lucide formatting targets")
endif()

find_program(LUCIDE_CLANG_TIDY NAMES clang-tidy)
if(NOT LUCIDE_CLANG_TIDY)
    message(STATUS "clang-tidy unavailable, skipping lucide-tidy")
elseif(NOT CMAKE_GENERATOR MATCHES "Ninja|Makefiles")
    message(STATUS "lucide-tidy requires a Ninja or Makefile compilation database")
elseif(lucide_targets)
    set(tidy_sources)
    foreach(target IN LISTS lucide_targets)
        set_property(TARGET ${target} PROPERTY EXPORT_COMPILE_COMMANDS ON)
        get_target_property(source_dir ${target} SOURCE_DIR)
        get_target_property(sources ${target} SOURCES)
        foreach(source IN LISTS sources)
            cmake_path(ABSOLUTE_PATH source BASE_DIRECTORY "${source_dir}" NORMALIZE)
            list(APPEND tidy_sources "${source}")
        endforeach()
    endforeach()
    add_custom_target(lucide-tidy
        COMMAND "${LUCIDE_CLANG_TIDY}" --quiet "--warnings-as-errors=*"
            -p "${CMAKE_BINARY_DIR}" ${tidy_sources}
        VERBATIM)
endif()
