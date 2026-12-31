#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
"""Exercise patched Veusz with SDK sip-build and the recipe's target Qt environment."""
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import tomllib

from setuptools import Distribution, Extension


def main(source):
    bindings = Path(os.environ["EMBER_QT_PY_SIPDIR"])
    spec = importlib.util.spec_from_file_location("pyqt_setuptools", source / "pyqt_setuptools.py")
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        sip = root / "recordpaint.sip"
        sip.write_bytes((source / "src/recordpaint/recordpaint.sip").read_bytes())
        ext = Extension("recordpaint", [str(sip)])
        dist = Distribution({"ext_modules": [ext], "cmdclass": {"build_ext": helper.sip_build_ext}})
        cmd = dist.get_command_obj("build_ext")
        cmd.ensure_finalized()
        cmd.build_temp = str(root)
        build = root / "sip-recordpaint"
        output = build / "output/recordpaint"
        output.mkdir(parents=True)
        header = output / "sip.h"
        # Resume an interrupted build, then reuse the complete output.
        generated = cmd.swig_sources(ext.sources, ext)
        assert generated and header.stat().st_size
        project = tomllib.loads((build / "pyproject.toml").read_text())
        assert project["tool"]["sip"]["project"]["sip-include-dirs"] == [str(bindings)]
        mtime = header.stat().st_mtime_ns
        assert cmd.swig_sources(ext.sources, ext) == generated
        assert header.stat().st_mtime_ns == mtime
        # Rebuild into the same directory and check the new code actually reached SIP.
        with sip.open("a") as f:
            f.write("\n%ModuleCode\n// veusz-sip-regenerated\n%End\n")
        # Give the input a strictly newer timestamp even on coarse file systems.
        os.utime(sip, ns=(mtime + 10**9, mtime + 10**9))
        sources = cmd.swig_sources(ext.sources, ext)
        assert any("veusz-sip-regenerated" in Path(p).read_text() for p in sources)
        assert "PyQt6" not in sys.modules
    print("PASS: target PyQt bindings, partial output, unchanged repeat, modified SIP input")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
