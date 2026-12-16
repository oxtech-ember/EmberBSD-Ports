#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Select the common mimalloc library for a Cargo links build-script override."""
import argparse
import json
from pathlib import Path


LINKS = ('mimalloc_sys2', 'mimalloc')


def write_override(libdir, output, library="mimalloc", links="mimalloc_sys2"):
    if links not in LINKS:
        raise ValueError('unknown mimalloc Cargo links name')
    if not libdir.is_absolute() or not libdir.is_dir():
        raise ValueError('mimalloc library search must be the prepared buildlink directory')
    if library not in ('mimalloc', 'mimalloc-embed'):
        raise ValueError('unknown shared mimalloc library')
    if not any((libdir / ('lib' + library + suffix)).is_file() for suffix in ('.so', '.dylib')):
        raise ValueError('selected shared mimalloc library is missing from buildlink: ' + library)
    text = (f'[{links}]\nrustc-link-lib = ' + json.dumps(['dylib=' + library]) +
            '\nrustc-link-search = ' + json.dumps([str(libdir)], ensure_ascii=False) + '\n')
    if links == 'mimalloc':
        # libmimalloc-sys exports DEP_MIMALLOC_INCLUDE_DIR for its consumers.
        headers = libdir.parent / 'include'
        if not (headers / 'mimalloc.h').is_file():
            raise ValueError('mimalloc headers are missing from buildlink')
        text += 'INCLUDE_DIR = ' + json.dumps(str(headers), ensure_ascii=False) + '\n'
    output.write_text(text)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--libdir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--library', choices=('mimalloc', 'mimalloc-embed'), default='mimalloc')
    parser.add_argument('--links', choices=LINKS, default='mimalloc_sys2')
    try:
        args = parser.parse_args()
        write_override(args.libdir, args.output, args.library, args.links)
    except (OSError, ValueError) as error:
        parser.exit(1, f'mimalloc Cargo override: {error}\n')


if __name__ == '__main__':
    main()
