#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Compare active inputs with recipe metadata. Keep versions out of the tests."""

from pathlib import Path
import re
import runpy
import tempfile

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


def verify_mesa_selection():
    helper = PORTS / "profiles/common-graphics/cross/mesa-graph.py"
    select = runpy.run_path(str(helper))["selection"]
    with tempfile.TemporaryDirectory() as tmp:
        state = Path(tmp)
        (state / "packages").write_text(
            "graphics/MesaLib MesaLib-1.2.3nb7\ngraphics/libepoxy libepoxy-4.5.6nb2\n"
            "graphics/MesaLib@native MesaLib-7.8.9\n")
        contents = state / "MesaLib.CONTENTS"
        contents.write_text("@name MesaLib-1.2.3nb7\n")
        graph = select(state, ["graphics/libepoxy"], state)
        if (graph["mesa"], graph["epoxy"]) != ("1.2.3", "4.5.6"):
            raise ValueError("pkg-config versions must omit package revisions")
        for invalid in ("@name MesaLib-1.2.3nb6\n", "@name MesaLib-1.2.3nb7\n" * 2):
            contents.write_text(invalid)
            try:
                select(state, [], state)
            except ValueError as error:
                if "require the accepted Mesa package" in str(error):
                    continue
                raise
            raise ValueError("accepted a different or duplicate Mesa identity")


def main():
    verify_mesa_selection()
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
