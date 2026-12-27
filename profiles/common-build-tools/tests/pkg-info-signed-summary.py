#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check the machine output of the installed pkg_info with a signed archive."""

import argparse
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pkg_info", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    for flags in (["-X"], ["-q", "-X"]):
        result = subprocess.run([args.pkg_info, *flags, args.archive], check=True,
                                capture_output=True, env={"LC_ALL": "C"})
        if b"Signature ok, signed by:" not in result.stderr:
            raise SystemExit("Use a signed archive and configure its trusted certificate.")
        lines = result.stdout.splitlines()
        if (sum(line.startswith(b"PKGNAME=") for line in lines) != 1 or
                any(b"=" not in line or not line.split(b"=", 1)[0].isupper()
                    for line in lines if line)):
            raise SystemExit("Unexpected data in the package summary")


if __name__ == "__main__":
    main()
