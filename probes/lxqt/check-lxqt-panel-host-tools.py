#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check shared Qt and LXQt host-tool routing on Linux and Darwin hosts."""

import argparse
import os
from pathlib import Path
import subprocess


VARIABLES = (
    "PKGBASE",
    "PKG_FAIL_REASON",
    "TOOL_DEPENDS",
    "CMAKE_CONFIGURE_ARGS",
    "EMBERBSD_LXQT_HOST_TOOLS",
    "TOOLBASE",
)
PACKAGES = ("x11/lxqt-panel", "graphics/screengrab")


def query(bmake, recipe, package, makeconf, cross, native_opsys, overlay):
    argv = [
        bmake,
        "-C",
        str(recipe),
    ]
    if overlay is not None:
        argv.extend(("-f", str(overlay / package / "Makefile")))
    argv.extend((
        "_MAKEVARS_MK=defined",
        "_PKGSRC_BARRIER=yes",
        "USE_CROSS_COMPILE=" + cross,
        "NATIVE_OPSYS=" + native_opsys,
    ))
    for variable in VARIABLES:
        argv.extend(("-v", variable))
    result = subprocess.run(
        argv,
        env={**os.environ, "MAKECONF": str(makeconf)},
        check=True,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    values = result.stdout.splitlines()
    if len(values) != len(VARIABLES):
        raise RuntimeError("Unexpected bmake response: " + repr(result.stdout))
    return dict(zip(VARIABLES, values))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pkgsrc", type=Path, required=True)
    parser.add_argument("--makeconf", type=Path, required=True)
    parser.add_argument("--bmake", required=True)
    parser.add_argument("--recipe-overlay", type=Path)
    args = parser.parse_args()
    pkgsrc = args.pkgsrc.resolve(strict=True)
    makeconf = args.makeconf.resolve(strict=True)
    overlay = args.recipe_overlay.resolve(strict=True) if args.recipe_overlay else None

    for native_opsys in ("Linux", "Darwin"):
        cross_results = {}
        for package in PACKAGES:
            recipe = pkgsrc / package
            cross = query(args.bmake, recipe, package, makeconf, "yes", native_opsys, overlay)
            if cross["PKGBASE"] != recipe.name:
                raise RuntimeError("Wrong package identity: " + cross["PKGBASE"])
            if cross["PKG_FAIL_REASON"]:
                raise RuntimeError(
                    package + " cross prerequisites failed on " + native_opsys
                    + ": " + cross["PKG_FAIL_REASON"]
                )
            if not cross["TOOLBASE"]:
                raise RuntimeError("Cross host-tool prefix is empty on " + native_opsys)
            scanner_dir = cross["TOOLBASE"] + "/qt6/lib/cmake/Qt6WaylandScannerTools"
            scanner_arg = "-DQt6WaylandScannerTools_DIR:PATH=" + scanner_dir
            if scanner_arg not in cross["CMAKE_CONFIGURE_ARGS"]:
                raise RuntimeError(
                    package + " does not use Qt6WaylandScannerTools from TOOLBASE on "
                    + native_opsys
                )
            if "qt6-qttools>=" not in cross["TOOL_DEPENDS"]:
                raise RuntimeError(package + " lacks the native Qt tools dependency")
            cross_results[package] = cross

        panel = cross_results["x11/lxqt-panel"]
        lxqt_host = panel["EMBERBSD_LXQT_HOST_TOOLS"] or panel["TOOLBASE"]
        if "-Dlxqt2-build-tools_DIR=" + lxqt_host + "/share/cmake/lxqt2-build-tools" \
                not in panel["CMAKE_CONFIGURE_ARGS"]:
            raise RuntimeError("Panel does not select the native LXQt modules")
        qt_host = panel["TOOLBASE"] + "/qt6/lib/cmake/Qt6LinguistTools"
        if "-DQt6LinguistTools_DIR:PATH=" + qt_host not in panel["CMAKE_CONFIGURE_ARGS"]:
            raise RuntimeError("Panel does not select the native Qt LinguistTools")

        for package in PACKAGES:
            recipe = pkgsrc / package
            native = query(args.bmake, recipe, package, makeconf, "no", native_opsys, overlay)
            if "lxqt-build-tools>=2.5.0" not in native["TOOL_DEPENDS"]:
                raise RuntimeError(package + " lost its native LXQt build-tools dependency")
            if "qt6-qttools-" not in native["TOOL_DEPENDS"]:
                raise RuntimeError(package + " lost its native Qt tools dependency")
            if "Qt6WaylandScannerTools_DIR" in native["CMAKE_CONFIGURE_ARGS"]:
                raise RuntimeError(package + " applies cross scanner paths in native mode")
            if "Qt6LinguistTools_DIR:PATH=" in native["CMAKE_CONFIGURE_ARGS"]:
                raise RuntimeError(package + " applies cross Qt tools paths in native mode")
        print("PASS: LXQt panel and screengrab use TOOLBASE Qt Wayland tools on "
              + native_opsys)


if __name__ == "__main__":
    main()
