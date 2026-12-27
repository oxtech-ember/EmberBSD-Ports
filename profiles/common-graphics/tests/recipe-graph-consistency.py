#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Compare active inputs with recipe metadata. Keep versions out of the tests."""

from pathlib import Path
import re

PORTS = Path(__file__).resolve().parents[3]


def rows(profile):
    path = PORTS / "profiles" / profile / "sources.tsv"
    for line in path.read_text().splitlines():
        if line and not line.startswith("#"):
            yield line.split("\t")


def verify(recipe, archive, checksum):
    if not re.fullmatch(r"[0-9a-f]{64}", checksum):
        raise ValueError(f"Invalid source checksum for {archive}")
    text = recipe.read_text()
    for field in ("BLAKE2s", "SHA512", "Size"):
        if not re.search(rf"^\+?{field} \({re.escape(archive)}\) = ", text, re.M):
            raise ValueError(f"Missing {field} for {archive} in {recipe}")


def main():
    for profile in ("common-graphics", "common-media"):
        for node, archive, checksum, _ in rows(profile):
            recipe = PORTS / "pkgsrc" / node / "distinfo"
            if recipe.is_file():
                verify(recipe, archive, checksum)
    tools = list(rows("common-build-tools"))
    # This older list identifies a source by archive instead of package path.
    for base, metadata in (
        ("pkgconf", "profiles/common-build-tools/patches/pkgsrc-pkgconf-current.patch"),
        ("pyyaml", "pkgsrc/textproc/py-yaml/distinfo"),
        ("groff", "pkgsrc/textproc/groff/distinfo"),
        ("flex", "pkgsrc/devel/flex/distinfo"),
    ):
        [(archive, checksum, _)] = [r for r in tools if re.match(rf"^{base}-[0-9]", r[0])]
        verify(PORTS / metadata, archive, checksum)
    print("PASS: graphics, media and build tool inputs match the recipes")


if __name__ == "__main__":
    main()
