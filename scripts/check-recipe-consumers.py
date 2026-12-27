#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check active consumers of changed recipes without a new pkgsrc export."""

import argparse
import os
from pathlib import Path
import re
import runpy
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
    if nodes:
        yield from stale_exact_cmake(root, nodes, state or (_literal_releases(root, nodes), []))
    if state is not None and nodes:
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
            # A checksum table is a receipt, even when the archive has left the recipe.
            if path.suffix == ".md" and re.fullmatch(
                    r"\s*\|\s*`[^\s`]+\.tgz`\s*\|\s*`[a-fA-F0-9]{64}`\s*\|\s*", line):
                continue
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
    selector = runpy.run_path(str(Path(__file__).with_name("graph-packages.py")))
    names = selector["load_packages"](state)
    edges = []
    with (state / "edges").open() as stream:
        for number, line in enumerate(stream, 1):
            fields = line.split()
            if not fields:
                continue
            if len(fields) != 2 or any(key not in names for key in fields):
                raise ValueError(f"invalid edges row {number}")
            edges.append(tuple(fields))
    return names, edges


def _literal_releases(root, nodes):
    """Compare literal releases in CI. Leave other make expressions to the graph."""
    releases = {}
    for node in nodes:
        path = root / "pkgsrc" / node / "Makefile"
        if not path.is_file():
            continue
        text = path.read_text()
        fields = {}
        for key, value in re.findall(
                r"^(DISTNAME|PKGNAME|PKGREVISION)[ \t]*[:?+]?=([^#\n]*)", text, re.M):
            fields[key] = value.strip() if key not in fields else ""
        identity = _identity(fields.get("DISTNAME", ""))
        revision = fields.get("PKGREVISION", "0")
        if not identity or not revision.isdecimal():
            continue
        base, release = identity
        if "PKGNAME" in fields:
            # This substitution changes the base only. It retains the literal release.
            rename = re.fullmatch(r"([\w.+-]+)-" + re.escape("${DISTNAME:C/^.*-//}"), fields["PKGNAME"])
            if not rename:
                continue
            base = rename[1]
        releases[node] = f"{base}-{release}" + (f"nb{revision}" if int(revision) else "")
    return releases


def _literal_state(root, nodes):
    """Follow direct DEPENDS paths in either direction without a pkgsrc export."""
    if not nodes:
        return {}, []
    consumers = set(nodes)
    # One Git query for all reverse references. Read only the candidate recipes.
    matches = subprocess.run(
        ["git", "grep", "-lzF", "-f", "-", "--", "pkgsrc/*/*/Makefile"],
        cwd=root, input="".join(f"../../{node}\n" for node in sorted(nodes)),
        stdout=subprocess.PIPE, text=True)
    if matches.returncode not in (0, 1):
        matches.check_returncode()
    consumers.update(str(Path(p).parent.relative_to("pkgsrc"))
                     for p in matches.stdout.split("\0") if p)
    edges = set()
    for consumer in consumers:
        for _, _, _, provider, _ in _constraints(root / "pkgsrc" / consumer / "Makefile"):
            if provider and (consumer in nodes or provider in nodes):
                edges.add((provider, consumer))
    return _literal_releases(root, nodes | {dep for dep, _ in edges}), edges


def _cmake_key(name):
    return re.sub(r"[-_.]", "", name).lower()


def stale_exact_cmake(root, nodes, state):
    names, edges = state
    versions = {}
    for node, name in names.items():
        if node.removesuffix("@native") not in nodes:
            continue
        identity = _identity(name)
        if identity:
            base, release = identity
            version = _version(re.sub(r"nb\d+$", "", release))
            for alias in {base, re.sub(r"-(libs|headers|devel|dev)$", "", base)}:
                versions.setdefault(_cmake_key(alias), {})[version] = name
    if not versions:
        return
    consumers = {consumer.removesuffix("@native") for dep, consumer in edges
                 if dep.removesuffix("@native") in nodes}
    areas = [root / "profiles", root / "scripts"]
    areas.extend(root / "pkgsrc" / node for node in sorted(consumers | nodes))
    for area in areas:
        for path in area.rglob("*"):
            if path.name != "CMakeLists.txt" and not path.name.endswith((".cmake", ".cmake.in")):
                continue
            if path.is_symlink() or not path.is_file() or {"probes", "tests"}.intersection(path.parts):
                continue
            text = re.sub(r"#[^\n]*", "", path.read_text())
            for pin in EXACT.finditer(text):
                choices = versions.get(_cmake_key(pin[1]), {})
                if len(choices) == 1 and _version(pin[2]) not in choices:
                    number = text.count("\n", 0, pin.start()) + 1
                    supplied = next(iter(choices.values()))
                    yield f"{path}:{number}: EXACT {pin[1]} {pin[2]} conflicts with {supplied}"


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
    changed = {key for key in names if key.removesuffix("@native") in nodes}
    affected = {key: set() for key in changed}
    for dep, consumer in edges:
        if dep != consumer and dep in names and (dep in changed or consumer.removesuffix("@native") in nodes):
            affected.setdefault(consumer, set()).add(dep)

    def inspect(recipe, providers, check_own_api=False):
        for path in (root / "pkgsrc" / recipe.removesuffix("@native") / "Makefile",
                     root / "pkgsrc" / recipe.removesuffix("@native") / "buildlink3.mk"):
            for number, kind, api, target, (base, op, text) in _constraints(path):
                matches = [provider for provider in providers if
                           (target == provider.removesuffix("@native") if kind == "DEPENDS" and target else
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

    for recipe in sorted(affected):
        yield from inspect(recipe, affected[recipe], check_own_api=recipe in changed)


def affected_names(nodes, state):
    names = {key.split("/")[1] for key in nodes}
    if state:
        packages, edges = state
        affected = {consumer for dep, consumer in edges if dep.removesuffix("@native") in nodes}
        for key, name in packages.items():
            if key.removesuffix("@native") in nodes or key in affected:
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
    try:
        state = _state(args.state) if args.state else _literal_state(Path("."), nodes)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    names = affected_names(nodes, state)
    errors = list(stale_consumers(Path("."), nodes, removed_archives(diff), names, state))
    for error in errors:
        print(error, file=sys.stderr)
    print(f"Checked {len(nodes)} changed recipes. Found {len(errors)} conflicts.")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
