if(MSVC OR CMAKE_CXX_COMPILER_FRONTEND_VARIANT STREQUAL "MSVC"
        OR NOT CMAKE_CXX_COMPILER_ID MATCHES "^(AppleClang|Clang|GNU)$")
    message(FATAL_ERROR
        "LUCIDE_ENABLE_SANITIZERS requires GCC or Clang with ASan and UBSan support."
    )
endif()

include(CheckCXXSourceCompiles)
include(CMakePushCheckState)

set(lucide_sanitizers -fsanitize=address,undefined)
set(lucide_sanitizer_flags ${lucide_sanitizers} -fno-omit-frame-pointer -fno-sanitize-recover=undefined)
cmake_push_check_state(RESET)
list(JOIN lucide_sanitizer_flags " " CMAKE_REQUIRED_FLAGS)
set(CMAKE_REQUIRED_LINK_OPTIONS "${lucide_sanitizers}")
check_cxx_source_compiles("int main() { return 0; }" LUCIDE_HAS_ASAN_UBSAN)
cmake_pop_check_state()
if(NOT LUCIDE_HAS_ASAN_UBSAN)
    message(FATAL_ERROR
        "Cannot compile and link with ASan and UBSan. Check the compiler and sanitizer runtimes."
    )
endif()

foreach(target IN LISTS lucide_targets)
    target_compile_options(${target} PRIVATE ${lucide_sanitizer_flags})
    get_target_property(kind ${target} TYPE)
    if(kind STREQUAL "EXECUTABLE")
        target_link_options(${target} PRIVATE ${lucide_sanitizers})
    endif()
endforeach()
