#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Select exact package names from a cross-bulk order without calling bmake."""

import argparse
from pathlib import Path
import re


def load_packages(state, wanted=None):
    """Read packages once. Target and @native are distinct graph nodes."""
    names = {}
    with (state / "packages").open(encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            fields = line.split()
            if len(fields) != 2:
                raise ValueError(f"invalid packages row {number}")
            node, name = fields
            if wanted is not None and node not in wanted:
                continue
            if node in names:
                raise ValueError(f"ambiguous graph node: {node}")
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9+_.-]*-[0-9][A-Za-z0-9+_.-]*", name):
                raise ValueError(f"invalid package name for {node}: {name}")
            names[node] = name
    return names


def select(state, roots):
    """Return only requested nodes, in caller order."""
    wanted = set(roots)
    if len(wanted) != len(roots):
        raise ValueError("duplicate graph node in the request")
    names = load_packages(state, wanted)
    missing = wanted.difference(names)
    if missing:
        raise ValueError("missing graph nodes: " + ", ".join(sorted(missing)))
    return [(node, names[node]) for node in roots]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("state", type=Path, metavar="STATE")
    parser.add_argument("roots", nargs="+", metavar="PKGPATH")
    args = parser.parse_args()
    try:
        rows = select(args.state, args.roots)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    for row in rows:
        print(*row)


if __name__ == "__main__":
    main()
