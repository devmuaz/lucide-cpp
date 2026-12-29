set(LUCIDE_VERSION_OVERRIDE "" CACHE STRING "Release tag or version supplied by the build (e.g. v0.2.0)")

function(lucide_resolve_version source_dir)
    set(version "${LUCIDE_VERSION_OVERRIDE}")
    if(version STREQUAL "" AND EXISTS "${source_dir}/.git")
        find_package(Git QUIET)
        if(Git_FOUND)
            # Pin Git to this checkout (including submodules and worktrees), even inside a host Git hook.
            execute_process(
                COMMAND "${CMAKE_COMMAND}" -E env --unset=GIT_DIR --unset=GIT_WORK_TREE
                    --unset=GIT_COMMON_DIR --unset=GIT_OBJECT_DIRECTORY
                    "${GIT_EXECUTABLE}" --git-dir=.git describe --tags --abbrev=0 --match "v[0-9]*.[0-9]*.[0-9]*"
                WORKING_DIRECTORY "${source_dir}"
                RESULT_VARIABLE result OUTPUT_VARIABLE tag OUTPUT_STRIP_TRAILING_WHITESPACE ERROR_QUIET)
            if(result EQUAL 0)
                set(version "${tag}")
            endif()
        endif()
    endif()

    # git archive expands the placeholder. Release assets carry the exact tag.
    if(version STREQUAL "" AND EXISTS "${source_dir}/cmake/ArchiveVersion.txt")
        file(READ "${source_dir}/cmake/ArchiveVersion.txt" version)
        string(STRIP "${version}" version)
        if(version MATCHES "^[$]Format:")
            set(version "")
        endif()
    endif()
    if(version STREQUAL "")
        set(version "0.1.0")
    endif()

    # project() requires a numeric version. Preserve any prerelease suffix separately.
    set(number "(0|[1-9][0-9]*)")
    set(identifier "(0|[1-9][0-9]*|[0-9]*[A-Za-z-][0-9A-Za-z-]*)")
    if(NOT version MATCHES "^v?((${number}[.]${number}[.]${number})(-${identifier}([.]${identifier})*)?)$")
        message(FATAL_ERROR
            "Invalid Lucide version '${version}'. Expected vMAJOR.MINOR.PATCH "
            "or a prerelease such as v0.2.0-beta.1")
    endif()
    set(Lucide_VERSION_NUMBER "${CMAKE_MATCH_2}" PARENT_SCOPE)
    set(Lucide_VERSION_FULL "${CMAKE_MATCH_1}" PARENT_SCOPE)
endfunction()
