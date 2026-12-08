#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Check that the host compiler sets install ccache, which Clang cross builds need."""
from pathlib import Path

sets = Path(__file__).resolve().parents[2] / 'profiles/package-sets'
for name in ('sdk-c', 'sdk-cxx'):
    roots = [line.strip() for line in (sets / (name + '.txt')).read_text().splitlines()
             if line.strip() and not line.lstrip().startswith('#')]
    if 'lang/clang@native' not in roots:
        raise SystemExit(name + ' no longer selects the host Clang')
    if roots.count('devel/ccache@native') != 1:
        raise SystemExit(name + ' must select devel/ccache@native exactly once: ' + repr(roots))
print('PASS: sdk-c and sdk-cxx install ccache with the host Clang')
