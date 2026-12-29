cmake_minimum_required(VERSION 3.24)
project(LucideConsumer LANGUAGES CXX)

if(FETCHCONTENT_SOURCE_DIR_LUCIDE)
    include(FetchContent)
    FetchContent_Declare(Lucide SOURCE_DIR "${FETCHCONTENT_SOURCE_DIR_LUCIDE}")
    FetchContent_MakeAvailable(Lucide)
    foreach(field IN ITEMS VERSION_FULL VERSION_NUMBER VERSION_MAJOR VERSION_MINOR VERSION_PATCH)
        get_directory_property(Lucide_${field} DIRECTORY "${lucide_SOURCE_DIR}" DEFINITION Lucide_${field})
    endforeach()
else()
    find_package(Lucide CONFIG REQUIRED)
    if(NOT Lucide_VERSION STREQUAL Lucide_VERSION_NUMBER)
        message(FATAL_ERROR "Inconsistent installed numeric version")
    endif()
endif()

if(TARGET Lucide::ImGui OR NOT TARGET Lucide::Core)
    message(FATAL_ERROR "A Core consumer should only get Lucide::Core")
endif()
if(EXPECTED_TAG AND NOT "v${Lucide_VERSION_FULL}" STREQUAL EXPECTED_TAG)
    message(FATAL_ERROR "Expected ${EXPECTED_TAG}, got Lucide ${Lucide_VERSION_FULL}")
endif()

add_executable(consumer main.cpp)
target_link_libraries(consumer PRIVATE Lucide::Core)
target_compile_definitions(consumer PRIVATE
    EXPECTED_VERSION="${Lucide_VERSION_FULL}"
    EXPECTED_MAJOR=${Lucide_VERSION_MAJOR}
    EXPECTED_MINOR=${Lucide_VERSION_MINOR}
    EXPECTED_PATCH=${Lucide_VERSION_PATCH})
enable_testing()
add_test(NAME Lucide.Consumer COMMAND consumer)
