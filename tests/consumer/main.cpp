#include <Lucide/Icons/Download.hpp>
#include <Lucide/Version.hpp>

static_assert(!Lucide::Download.triangles.empty());
static_assert(Lucide::Download.viewBoxSize == 24);

#ifdef EXPECTED_VERSION
static_assert(Lucide::Version == EXPECTED_VERSION);
#endif
#ifdef EXPECTED_MAJOR
static_assert(Lucide::VersionMajor == EXPECTED_MAJOR);
static_assert(Lucide::VersionMinor == EXPECTED_MINOR);
static_assert(Lucide::VersionPatch == EXPECTED_PATCH);
#endif

int main() {
    return Lucide::Version.empty() ? 1 : 0;
}
