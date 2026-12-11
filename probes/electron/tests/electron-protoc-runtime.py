#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
"""Compare the GN host tool with the selected SDK protoc on a real schema."""
import argparse
from pathlib import Path
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--sdk-protoc', type=Path, required=True)
parser.add_argument('--gn-protoc', type=Path, required=True)
options = parser.parse_args()

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    (root / 'test.proto').write_text(
        'syntax = "proto3";\nmessage Sample { uint64 value = 1; }\n')

    def descriptor(tool):
        # Execute the requested path. Resolving it here can hide loader failures.
        output = root / 'test.pb'
        output.unlink(missing_ok=True)
        subprocess.run([tool.absolute(), '--proto_path=.', '--descriptor_set_out=test.pb',
                        'test.proto'], cwd=root, env={}, check=True)
        return output.read_bytes()

    expected = descriptor(options.sdk_protoc)
    assert expected and descriptor(options.gn_protoc) == expected

print('PASS: GN and SDK protoc produced the same descriptor without loader overrides')
