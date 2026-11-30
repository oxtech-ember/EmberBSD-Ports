#!/usr/bin/env python3
"""Check exact tcpreplay pkg-config cleanup and static linker flags."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path


if len(sys.argv) != 5:
    raise SystemExit(
        f"usage: {sys.argv[0]} PKGCONF AWK FILTER_AWK TEST_ROOT"
    )

pkgconf, awk, filter_awk, test_root = sys.argv[1:]
test_root = Path(test_root).resolve()
buildlink_dir = test_root / "tcpreplay.work.fixture" / ".buildlink"
if "." not in str(buildlink_dir):
    raise SystemExit("test buildlink path must include a dot")

with tempfile.TemporaryDirectory(prefix="tcpreplay-pkgconfig-", dir=test_root) as tmp:
    pc_dir = Path(tmp)
    source_pc = pc_dir / "libtcpreplay.pc.in"
    filtered_pc = pc_dir / "libtcpreplay.pc"
    source_pc.write_text(
        "\n".join(
            (
                "prefix=/usr/pkg",
                "libdir=${prefix}/lib",
                "",
                "Name: libtcpreplay",
                "Description: tcpreplay static metadata regression",
                "Version: 4.6.4",
                "Libs: -L${libdir} -ltcpreplay",
                "Libs.private: "
                f"-L{buildlink_dir}/lib -lpcap -lintl -lrt "
                f"-L{buildlink_dir}/lib64 -lnear64 "
                f"-L{buildlink_dir}.other/lib -lnear-dot",
                "",
            )
        )
    )
    with filtered_pc.open("w") as output:
        subprocess.run(
            [awk, "-v", f"buildlink_dir={buildlink_dir}", "-f", filter_awk, source_pc],
            check=True,
            text=True,
            stdout=output,
        )

    env = os.environ.copy()
    env["PKG_CONFIG_LIBDIR"] = str(pc_dir)
    env.pop("PKG_CONFIG_PATH", None)
    resolved_pc = subprocess.run(
        [pkgconf, "--path", "libtcpreplay"],
        env=env,
        check=True,
        text=True,
        stdout=subprocess.PIPE,
    ).stdout.strip()
    if Path(resolved_pc).resolve() != filtered_pc.resolve():
        raise SystemExit(f"pkgconf used unexpected metadata file: {resolved_pc}")
    result = subprocess.run(
        [pkgconf, "--static", "--libs", "libtcpreplay"],
        env=env,
        check=True,
        text=True,
        stdout=subprocess.PIPE,
    )
    flags = result.stdout.split()
    for library in ("-ltcpreplay", "-lpcap", "-lintl", "-lrt", "-lnear64", "-lnear-dot"):
        if library not in flags:
            raise SystemExit(
                f"static pkg-config output omits {library}: {result.stdout.strip()}"
            )
    for path in (f"-L{buildlink_dir}/lib64", f"-L{buildlink_dir}.other/lib"):
        if path not in flags:
            raise SystemExit(
                f"static pkg-config output lost nearby flag {path}: {result.stdout.strip()}"
            )
    if f"-L{buildlink_dir}/lib" in flags:
        raise SystemExit("static pkg-config output retains the exact buildlink flag")

print("PASS: static flags drop only the exact private buildlink path")
