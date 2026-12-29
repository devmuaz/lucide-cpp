"""Generate renderer-independent C++20 meshes and optional Dear ImGui callbacks from lucide-static."""

import argparse
import hashlib
import io
import math
import os
import re
import shutil
import stat
import sys
import tarfile
import time
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import shapely
from shapely.geometry import LineString, Point, Polygon
from svgelements import SVG, Close, Line, Move, Shape
from svgelements import Path as SvgPath

COLLECTION_VERSION = "0.468.0"
ICON_COUNT = 1544
ARCHIVE_SHA256 = "d87c47325f0b2ac3ad2d6f056889da32b8f1216eafe4ed6534bc02786effe8cc"
# SVG units. Quantization and curve subdivision are fixed at generation time.
GRID = 1 / 256


def silhouette(stream):
    parts = []
    for shape in SVG.parse(stream).elements():
        if not isinstance(shape, Shape):
            continue
        for path in SvgPath(shape).as_subpaths():
            points = []
            for segment in path:
                if isinstance(segment, Move):
                    points.append(tuple(segment.end))
                    continue
                steps = (
                    1
                    if isinstance(segment, (Line, Close))
                    else max(1, math.ceil(segment.length() / 0.5))
                )
                points.extend(
                    tuple(segment.point(i / steps)) for i in range(1, steps + 1)
                )
            if points:
                centerline = (
                    LineString(points) if len(set(points)) > 1 else Point(points[0])
                )
                parts.append(
                    centerline.buffer(
                        shape.stroke_width / 2,
                        quad_segs=8,
                        cap_style="round",
                        join_style="round",
                    )
                )
                if shape.fill.value is not None:
                    parts.append(Polygon(points))
    # Union before triangulating so semi-transparent glyphs have even opacity at crossings.
    outline = shapely.union_all(parts).simplify(0.025, preserve_topology=True)
    return shapely.orient_polygons(shapely.set_precision(outline, GRID))


def offset_normal(previous, point, following):
    """Outward unit offset at a corner, bounded at needle-like concave joins."""

    def normal(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        return dy / length, -dx / length

    ax, ay = normal(previous, point)
    bx, by = normal(point, following)
    divisor = max(0.25, 1 + ax * bx + ay * by)
    return round((ax + bx) / divisor / GRID), round((ay + by) / divisor / GRID)


def mesh(outline):
    vertices, indices, ends = [], [], []
    for polygon in shapely.get_parts(outline):
        lookup = {}
        for ring in (polygon.exterior, *polygon.interiors):
            points = list(ring.coords)[:-1]
            for i, point in enumerate(points):
                lookup[point] = len(vertices)
                normal = offset_normal(
                    points[i - 1], point, points[(i + 1) % len(points)]
                )
                vertices.append(
                    (round(point[0] / GRID), round(point[1] / GRID), *normal)
                )
            ends.append(len(vertices))
        for triangle in shapely.get_parts(
            shapely.constrained_delaunay_triangles(polygon)
        ):
            corners = list(triangle.exterior.coords)[:3]
            if not triangle.exterior.is_ccw:
                corners.reverse()
            indices.extend(lookup[p] for p in corners)
    return vertices, indices, ends


def lines(items):
    rows = []
    indent = " " * 12  # Two namespaces and the array initializer.
    line = indent
    for item in items:
        if len(line) + len(item) + 2 > 110:
            rows.append(line.rstrip())
            line = indent
        line += item + ", "
    rows.append(line.rstrip())
    return "\n".join(rows)


NOTICE = f"// Generated from lucide-static {COLLECTION_VERSION}. See Lucide-ISC.txt and Feather-MIT.txt.\n#pragma once\n"


def generate_icon(root, name, stream):
    vertices, indices, ends = mesh(silhouette(stream))
    count = len(vertices)
    if not (
        0 < count <= 65535
        and indices
        and len(indices) % 3 == 0
        and min(indices) >= 0
        and max(indices) < count
        and ends
        and ends[-1] == count
        and all(b - a >= 3 for a, b in zip([0] + ends, ends))
        and all(-32768 <= n <= 32767 for vertex in vertices for n in vertex)
    ):
        raise ValueError(f"Invalid mesh for {name}")
    data = f"detail::{name}Data"
    core = f"""{NOTICE}
#include <Lucide/Icon.hpp>

namespace Lucide {{
    namespace {data} {{
        inline constexpr Vertex vertices[] = {{
{lines(["{" + ", ".join(map(str, v)) + "}" for v in vertices])}
        }};
        inline constexpr std::uint16_t triangles[] = {{
{lines(map(str, indices))}
        }};
        inline constexpr std::uint16_t contours[] = {{ {", ".join(map(str, ends))} }};
    }} // namespace {data}

    inline constexpr Icon {name}{{
        {data}::vertices, {data}::triangles, {data}::contours
    }};
}} // namespace Lucide
"""
    adapter = f"""{NOTICE}
#include <Lucide/Icons/{name}.hpp>
#include <Lucide/ImGui.hpp>

namespace Lucide::ImGui {{
    inline constexpr auto {name} = &Icon<::Lucide::{name}>;
}} // namespace Lucide::ImGui
"""
    (root / "Icons" / f"{name}.hpp").write_text(core, encoding="utf-8", newline="\n")
    (root / "ImGui" / f"{name}.hpp").write_text(adapter, encoding="utf-8", newline="\n")


def status(message):
    print(message, file=sys.stderr, flush=True)


def report_progress(completed, total, started, current=None):
    interactive = sys.stderr.isatty()
    # Keep redirected logs short, but always show the first and last counts.
    if not interactive and current and completed % math.ceil(total / 20):
        return
    remaining = total - completed
    message = f"{completed * 100 // total:3}% | {completed}/{total} generated | {remaining} left"
    if current:
        elapsed = time.monotonic() - started
        if completed and elapsed >= 1:
            minutes, seconds = divmod(math.ceil(elapsed * remaining / completed), 60)
            message += f" | ETA {minutes}:{seconds:02d}"
        message += f" | {current}"
    if interactive:
        width = shutil.get_terminal_size().columns - 1
        message = "\r" + message[:width].ljust(width)
    print(
        message,
        end="" if interactive and current else "\n",
        file=sys.stderr,
        flush=True,
    )


def generate_catalog(package, members, names, root, full):
    total = len(names)
    started = time.monotonic()
    completed = 0
    current = "output directories"
    try:
        for folder in ("Icons", "ImGui"):
            (root / folder).mkdir(parents=True, exist_ok=True)
        # Avoid repeated backward seeks through gzip. Keep All.hpp in slug order.
        for name, current in sorted(
            names.values(), key=lambda item: members[item[1]].offset
        ):
            report_progress(completed, total, started, current)
            with package.extractfile(members[current]) as stream:
                generate_icon(root, name, stream)
            completed += 1
        report_progress(completed, total, started)
        if full:
            current = "All.hpp"
            status(f"Writing {root / current}")
            includes = "".join(
                f"#include <Lucide/Icons/{name}.hpp>\n" for name, _ in names.values()
            )
            (root / current).write_text(
                NOTICE + "\n" + includes, encoding="utf-8", newline="\n"
            )
    except (KeyboardInterrupt, Exception) as error:
        if sys.stderr.isatty():
            status("")
        reason = "Interrupted" if isinstance(error, KeyboardInterrupt) else "Failed"
        status(
            f"{reason} at {current} | {completed}/{total} generated | {total - completed} left"
        )
        raise


def differences(staged, root, full):
    expected = {p.relative_to(staged) for p in staged.rglob("*.hpp")}
    for path in sorted(expected):
        if not (root / path).is_file():
            yield "missing", path
        elif (root / path).read_bytes() != (staged / path).read_bytes():
            yield "modified", path
    if full:
        for folder in ("Icons", "ImGui"):
            for path in sorted((root / folder).rglob("*.hpp")):
                if path.relative_to(root) not in expected:
                    yield "additional", path.relative_to(root)


def install_catalog(staged, root, changes):
    # All meshes have passed validation. Keep originals for rollback if a later
    # replacement fails or the user interrupts the update.
    replaced = []
    try:
        for _, path in changes:
            target = root / path
            if target.is_symlink():
                raise OSError(f"Refusing to replace a symlink: {target}")
            target.parent.mkdir(parents=True, exist_ok=True)
            backup = staged.parent / "backup" / path
            if target.exists():
                backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(target, backup)
            replaced.append(path)
            (staged / path).replace(target)
    except BaseException:
        for path in reversed(replaced):
            if (staged / path).exists():
                continue  # Replacement itself failed, so the original is intact.
            target = root / path
            backup = staged.parent / "backup" / path
            if backup.exists():
                backup.replace(target)
            else:
                target.unlink(missing_ok=True)
        raise


def remove_download(path, original):
    try:
        current = path.lstat()
        if (
            not os.path.samestat(original, current)
            or current.st_mtime_ns != original.st_mtime_ns
        ):
            status(f"Keeping {path} because it changed during generation")
            return
        path.unlink()
    except FileNotFoundError:
        return
    status(f"Removed {path}")


@contextmanager
def checked_archive(path, parser):
    original = path.lstat()
    # A partial download can fail validation. Don't discard an unrelated archive
    # passed by mistake under a different name.
    cleanup = path.name in {"lucide.tgz", f"lucide-static-{COLLECTION_VERSION}.tgz"}
    try:
        archive = path.read_bytes()
        if hashlib.sha256(archive).hexdigest() != ARCHIVE_SHA256:
            parser.error(f"archive does not match lucide-static {COLLECTION_VERSION}")
        cleanup = path.suffix.lower() == ".tgz"
        with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as package:
            yield package
    finally:
        if cleanup and stat.S_ISREG(original.st_mode):
            failed = sys.exc_info()[0] is not None
            try:
                remove_download(path, original)
            except OSError as error:
                if not failed:
                    raise
                status(f"Could not remove {path} ({error})")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Example subset: %(prog)s lucide.tgz camera download --output build/subset",
    )
    parser.add_argument(
        "archive", type=Path, help="lucide.tgz (removed on success, error or Ctrl+C)"
    )
    parser.add_argument(
        "icons", nargs="*", help="kebab-case icon names, defaults to the full release"
    )
    parser.add_argument("--output", required=True, type=Path, help="include directory")
    parser.add_argument(
        "--check", action="store_true", help="compare without updating the output"
    )
    args = parser.parse_args()
    started = time.monotonic()
    status(f"[1/3] Checking {args.archive} against lucide-static {COLLECTION_VERSION}")
    root = args.output / "Lucide"
    with checked_archive(args.archive, parser) as package:
        status("[2/3] Reading the icon catalog")
        members = {
            Path(m.name).stem: m
            for m in package
            if m.isfile() and re.fullmatch(r"package/icons/[a-z0-9-]+\.svg", m.name)
        }
        if len(members) != ICON_COUNT:
            parser.error("unexpected catalog size")
        missing = sorted(set(args.icons) - members.keys())
        if missing:
            parser.error("unknown icons: " + ", ".join(missing))
        names = {}
        for slug in sorted(set(args.icons) or members):
            name = "".join(part.capitalize() for part in slug.split("-"))
            if not name.isidentifier() or name.lower() in names:
                parser.error(f"ambiguous or invalid C++ name for {slug}")
            names[name.lower()] = (name, slug)
        status(f"[3/3] Generating {len(names)} of {len(members)} icons in {root}")
        # Only writes require staging on the destination filesystem for atomic rename.
        if not args.check:
            args.output.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=None if args.check else args.output) as directory:
            staged = Path(directory) / "Lucide"
            generate_catalog(package, members, names, staged, full=not args.icons)
            changes = list(
                differences(staged, root, full=args.check and not args.icons)
            )
            if args.check:
                for reason, path in changes:
                    status(f"{reason}: {root / path}")
                if changes:
                    parser.error(f"{len(changes)} generated headers differ")
            else:
                install_catalog(staged, root, changes)
    elapsed = time.monotonic() - started
    unit = "icon" if len(names) == 1 else "icons"
    action = "Verified" if args.check else "Generated"
    print(f"Done! {action} {len(names)} {unit} in {elapsed:.1f}s | {root}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except OSError as error:
        sys.exit(f"Error: {error}")
