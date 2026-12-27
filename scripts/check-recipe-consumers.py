#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check active consumers of changed recipes without a new pkgsrc export."""

import argparse
import os
from pathlib import Path
import re
import subprocess
import sys


def git(*args):
    return subprocess.check_output(["git", *args], text=True)


def changed_nodes(paths):
    nodes = set()
    for path in paths:
        parts = path.split("/")
        if len(parts) >= 4 and parts[0] == "pkgsrc":
            nodes.add("/".join(parts[1:3]))
    return nodes


def removed_archives(diff):
    """Use the source files that left distinfo. Keep other releases and patch files separate."""
    removed = set()
    current = set()
    for line in diff.splitlines():
        match = re.match(r"^([+-])Size \((.+?)\) = ", line)
        if match:
            (removed if match[1] == "-" else current).add(Path(match[2]).name)
    return removed - current


def stale_consumers(root, nodes, archives, names, state=None):
    """Inspect declared consumers, never historical probe inputs or device receipts."""
    for path in sorted((root / "profiles").glob("*/sources.tsv")):
        for number, row in enumerate(path.read_text().splitlines(), 1):
            fields = row.split("\t")
            if row.startswith("#") or len(fields) < 3:
                continue
            if archives.intersection(fields[:2]):
                yield f"{path}:{number}: archive removed from distinfo"
            elif fields[0] in nodes and len(fields) == 4:
                info = root / "pkgsrc" / fields[0] / "distinfo"
                if info.is_file():
                    files = {Path(s).name for s in re.findall(r"^Size \((.+?)\) = ", info.read_text(), re.M)}
                    if files and fields[1] not in files:
                        yield f"{path}:{number}: {fields[1]} is absent from {info}"
    for node in sorted(nodes):
        directory = root / "pkgsrc" / node
        source = directory / "files" / "SOURCE"
        if source.is_file() and (directory / "Makefile").is_file():
            make = (directory / "Makefile").read_text()
            # Check only a literal release recorded by the recipe itself.
            version = re.search(r"^DISTNAME=\s*[^\s$]+-([0-9]+(?:\.[0-9]+)+)\s*$", make, re.M)
            value = re.search(r"^(?:Version|Release):\s*v?(\d+(?:\.\d+)+)(?=,|\s|$)", source.read_text(), re.M)
            if version and value and version[1] != value[1]:
                yield f"{source}: release {value[1]} conflicts with DISTNAME {version[1]}"
    if state is not None and nodes:
        yield from stale_exact_cmake(root, nodes, state)
        yield from incompatible_direct_constraints(root, nodes, state)
    if not names and not archives:
        return
    # Match package operands, not ABI numbers or CMake minimum versions.
    bases = "|".join(re.escape(s) for s in sorted(names))
    pin = re.compile(rf"(?<![\w.+-])(?:{bases})-\d[\w.+-]*")
    for path in sorted(p for base in ("profiles", "scripts") for p in (root / base).rglob("*")):
        if path.suffix not in {".sh", ".py", ".rb", ".md"} or "tests" in path.parts:
            continue
        if path.name.endswith("validation.md") or path.is_symlink():
            continue
        for number, line in enumerate(path.read_text().splitlines(), 1):
            if archives and any(archive in line for archive in archives):
                yield f"{path}:{number}: source archive removed from distinfo"
            if not names or ("pkg_" not in line and ".tgz" not in line):
                continue
            if not re.search(r"\bpkg_(?:add|delete|info)\b|\.tgz\b", line):
                continue
            if pin.search(line):
                yield f"{path}:{number}: use the package name from STATE/packages"


VERSION = re.compile(r"^(\d+(?:\.\d+)*)(?:nb(\d+))?$")
PKGNAME = re.compile(r"^(.+)-(\d+(?:\.\d+)*(?:nb\d+)?)$")
FLOOR = re.compile(r"^([\w.+-]+)(>=|>)(\d+(?:\.\d+)*(?:nb\d+)?)$")
EXACT = re.compile(r"\bfind_package\s*\(\s*([\w.+-]+)\s+(\d+(?:\.\d+)*)\s+EXACT\b", re.I)


def _version(text):
    match = VERSION.fullmatch(text)
    if not match:
        return None
    parts = list(map(int, match[1].split(".")))
    while len(parts) > 1 and parts[-1] == 0:
        parts.pop()
    return tuple(parts), int(match[2] or 0)


def _less(left, right):
    a, b = left[0], right[0]
    for x, y in zip(a + (0,) * (len(b) - len(a)), b + (0,) * (len(a) - len(b))):
        if x != y:
            return x < y
    return left[1] < right[1]


def _identity(name):
    match = PKGNAME.fullmatch(name)
    return match.groups() if match else None


def _state(state):
    packages = {}
    for line in (state / "packages").read_text().splitlines():
        fields = line.split()
        if len(fields) == 2:
            path, name = fields
            packages.setdefault(path.removesuffix("@native"), []).append((path.endswith("@native"), name))
    names = {path: next((name for native, name in choices if not native), choices[0][1])
             for path, choices in packages.items()}
    edges = [tuple(part.removesuffix("@native") for part in line.split())
             for line in (state / "edges").read_text().splitlines() if len(line.split()) == 2]
    return names, edges  # Edges are dependency first, consumer second.


def _cmake_name_matches(name, pkgbase):
    key = re.sub(r"\W", "", name.lower())
    base = pkgbase.lower()
    candidates = {re.sub(r"\W", "", base)}
    for suffix in ("-libs", "-headers", "-devel", "-dev"):
        if base.endswith(suffix):
            candidates.add(re.sub(r"\W", "", base[:-len(suffix)]))
    return any(key == candidate or (len(key) >= 3 and candidate.startswith(key)) for candidate in candidates)


def _cmake_paths(root, consumers):
    paths = {path for area in (root / "profiles", root / "scripts") if area.is_dir()
             for path in area.rglob("*") if path.is_file()}
    paths.update(path for consumer in consumers for path in (root / "pkgsrc" / consumer).rglob("*")
                 if path.is_file())
    return sorted(path for path in paths if not {"tests", "probes"}.intersection(path.parts)
                  and (path.name == "CMakeLists.txt" or path.name.endswith(".cmake")
                       or path.name.endswith(".cmake.in")))


def stale_exact_cmake(root, nodes, state):
    names, edges = state
    consumers = {consumer for dependency, consumer in edges if dependency in nodes}
    for node in sorted(nodes):
        identity = _identity(names.get(node, ""))
        if not identity:
            continue
        pkgbase, release = identity
        version = _version(re.sub(r"nb\d+$", "", release))
        if version is None:
            continue
        for path in _cmake_paths(root, consumers):
            try:
                lines = path.read_text().splitlines()
            except (OSError, UnicodeError):
                continue
            for number, line in enumerate(lines, 1):
                pin = EXACT.search(line)
                requested = _version(pin[2]) if pin and _cmake_name_matches(pin[1], pkgbase) else None
                if requested is not None and requested != version:
                    yield f"{path}:{number}: EXACT {pin[1]} {pin[2]} conflicts with {names[node]}"


def _constraints(path):
    """Read only literal DEPENDS and BUILDLINK_API_DEPENDS floors."""
    if not path.is_file():
        return
    pending = ""
    for number, raw in enumerate(path.read_text().splitlines(), 1):
        more = raw.rstrip().endswith("\\")
        pending += raw.rstrip().removesuffix("\\") + (" " if more else "")
        if more:
            continue
        line, pending = pending.split("#", 1)[0].strip(), ""
        assignment = re.match(r"(DEPENDS|BUILDLINK_API_DEPENDS\.([\w.+-]+))\s*\+?=\s*(.*)$", line)
        if not assignment:
            continue
        kind, api_name, rhs = assignment.groups()
        for word in rhs.split():
            target, operand = None, word
            if kind == "DEPENDS" and ":" in word:
                operand, relative = word.split(":", 1)
                if relative.startswith("../../"):
                    try:
                        target = str(Path(os.path.normpath(path.parent / relative)).relative_to(path.parents[2]))
                    except ValueError:
                        continue
            match = FLOOR.fullmatch(operand)
            if match:
                yield number, kind, api_name, target, match.groups()


def incompatible_direct_constraints(root, nodes, state):
    names, edges = state
    incoming = {node: {consumer for dep, consumer in edges if dep == node} for node in nodes}
    outgoing = {node: {dep for dep, consumer in edges if consumer == node} for node in nodes}

    def inspect(recipe, providers, check_own_api=False):
        for path in (root / "pkgsrc" / recipe / "Makefile", root / "pkgsrc" / recipe / "buildlink3.mk"):
            for number, kind, api, target, (base, op, text) in _constraints(path):
                matches = [provider for provider in providers if
                           (target == provider if kind == "DEPENDS" and target else
                            _identity(names.get(provider, "")) and
                            _identity(names[provider])[0].lower() == base.lower())]
                match = matches[0] if len(matches) == 1 else None
                if match is None and check_own_api and kind != "DEPENDS":
                    identity = _identity(names.get(recipe, ""))
                    if identity and identity[0].lower() == base.lower():
                        match = recipe
                identity = _identity(names.get(match, "")) if match else None
                floor = _version(text)
                supplied = _version(identity[1]) if identity else None
                if floor and supplied and (_less(supplied, floor) or (op == ">" and supplied == floor)):
                    yield f"{path}:{number}: {base}{op}{text} exceeds {names[match]}"

    for node in sorted(nodes):
        if node not in names:
            continue
        yield from inspect(node, outgoing[node], check_own_api=True)
        for consumer in sorted(incoming[node]):
            yield from inspect(consumer, {node})


def affected_names(nodes, state):
    names = {key.split("/")[1] for key in nodes}
    if state:
        packages, edges = state
        affected = {consumer for dep, consumer in edges if dep.removesuffix("@native") in nodes}
        for key, name in packages.items():
            if key in nodes or key in affected:
                names.add(name.rsplit("-", 1)[0])
    return names


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="Git revision before the change")
    parser.add_argument("--state", type=Path, help="cross-bulk state for package aliases and reverse dependencies")
    args = parser.parse_args()
    base = git("rev-parse", "--verify", "--end-of-options", args.base + "^{commit}").strip()
    paths = git("diff", "--no-renames", "--name-only", "-z", base, "--", "pkgsrc", "profiles").split("\0")
    nodes = changed_nodes(paths)
    diff = git("diff", "--no-renames", "-U0", base, "--", "pkgsrc/*/*/distinfo")
    state = _state(args.state) if args.state else None
    names = affected_names(nodes, state)
    errors = list(stale_consumers(Path("."), nodes, removed_archives(diff), names, state))
    for error in errors:
        print(error, file=sys.stderr)
    print(f"Checked {len(nodes)} changed recipes. Found {len(errors)} conflicts.")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
