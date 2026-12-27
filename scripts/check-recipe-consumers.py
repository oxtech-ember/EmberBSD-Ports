#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check active consumers of changed recipes without a new pkgsrc export."""

import argparse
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


def stale_consumers(root, nodes, archives, names):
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


def affected_names(nodes, state):
    names = {key.split("/")[1] for key in nodes}
    if state:
        edges = [line.split() for line in (state / "edges").read_text().splitlines()]
        affected = {consumer for dep, consumer in edges if dep.removesuffix("@native") in nodes}
        for row in (state / "packages").read_text().splitlines():
            key, name = row.split()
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
    names = affected_names(nodes, args.state)
    errors = list(stale_consumers(Path("."), nodes, removed_archives(diff), names))
    for error in errors:
        print(error, file=sys.stderr)
    print(f"Checked {len(nodes)} changed recipes. Found {len(errors)} conflicts.")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
