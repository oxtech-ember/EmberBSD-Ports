#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Use the graph of the accepted build for graphics consumers."""

import json
from pathlib import Path
import re
import runpy
import sys


SELECTOR = Path(__file__).resolve().parents[3] / "scripts/graph-packages.py"
MESA = "graphics/MesaLib"
EPOXY = "graphics/libepoxy"


def release(name, base):
    match = re.fullmatch(re.escape(base) + r"-(\d+(?:\.\d+)*)(?:nb\d+)?", name)
    if not match:
        raise ValueError(f"unexpected {base} package name: {name}")
    return match[1]


def selection(state, roots, bundle=None):
    names = dict(runpy.run_path(str(SELECTOR))["select"](state, [MESA, *roots]))
    result = {"packages": names, "mesa": release(names[MESA], "MesaLib"),
              "inputs": [str(Path(__file__).resolve()), str(SELECTOR), str(state / "packages")]}
    if EPOXY in names:
        result["epoxy"] = release(names[EPOXY], "libepoxy")
    if bundle:
        contents = next((bundle / path for path in ("source/MesaLib.CONTENTS", "MesaLib.CONTENTS")
                         if (bundle / path).is_file()), None)
        if not contents or [line for line in contents.read_text().splitlines()
                            if line.startswith("@name ")] != ["@name " + names[MESA]]:
            raise ValueError("require the accepted Mesa package: " + names[MESA])
        result["contents"] = str(contents)
    return result


if __name__ == "__main__":
    try:
        print(json.dumps(selection(Path(sys.argv[1]), sys.argv[3:], Path(sys.argv[2]))))
    except (OSError, ValueError) as error:
        sys.exit(str(error))
