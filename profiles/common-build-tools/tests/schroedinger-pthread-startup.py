#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check startup and shutdown of installed codec workers under a deadline."""
import argparse
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--library', default='/usr/pkg/lib/libschroedinger-1.0.so.0')
args = parser.parse_args()
probe = """
import ctypes
import sys

library = ctypes.CDLL(sys.argv[1])
library.schro_init.argtypes = []
library.schro_init.restype = None
library.schro_init()
for role in ('decoder', 'encoder'):
    create = getattr(library, f'schro_{role}_new')
    create.argtypes = []
    create.restype = ctypes.c_void_p
    release = getattr(library, f'schro_{role}_free')
    release.argtypes = [ctypes.c_void_p]
    release.restype = None
    for _ in range(3):
        handle = create()
        if not handle:
            raise RuntimeError(f'Schroedinger {role} constructor failed')
        release(handle)
    print(f'{role}: create/free PASS', flush=True)
"""
subprocess.run([sys.executable, '-I', '-c', probe, args.library], check=True, timeout=15)
