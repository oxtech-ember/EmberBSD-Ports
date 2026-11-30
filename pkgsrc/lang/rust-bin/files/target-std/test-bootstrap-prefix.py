#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
# Origin: EmberBSD (AI-assisted).
"""Check split Rust bootstrap selection and reject an unpinned compiler."""

import argparse
import json
from pathlib import Path
import subprocess

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--valid-command', type=Path, required=True,
               help='JSON array for llvm-producer.py with a valid --plan selection')
p.add_argument('--invalid-command', type=Path, required=True,
               help='JSON array for llvm-producer.py with an invalid --plan selection')
a = p.parse_args()

def read_command(path):
    command = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(command, list) or not command or not all(isinstance(x, str) for x in command):
        p.error(f'{path} must contain a JSON array of command strings')
    for option in ('--plan', '--host-prefix', '--bootstrap-prefix'):
        if option not in command:
            p.error(f'{path} command must include {option}')
    return command

valid = read_command(a.valid_command)
host_prefix = Path(valid[valid.index('--host-prefix') + 1]).resolve(strict=True)
bootstrap_prefix = Path(valid[valid.index('--bootstrap-prefix') + 1]).resolve(strict=True)
if host_prefix == bootstrap_prefix:
    p.error('valid case must select separate native and Rust bootstrap prefixes')
accepted = subprocess.run(valid, text=True, capture_output=True, check=False)
if accepted.returncode or 'Rust stage0 target std dist plan accepted for' not in accepted.stdout:
    raise SystemExit('valid split-prefix plan failed:\n' + accepted.stdout + accepted.stderr)

invalid = read_command(a.invalid_command)
rejected = subprocess.run(invalid, text=True, capture_output=True, check=False)
report = rejected.stdout + rejected.stderr
if rejected.returncode == 0 or 'selected Rust compiler is not the pinned 1.100.1 commit' not in report:
    raise SystemExit('invalid Rust bootstrap prefix was not rejected by the exact pin check:\n' + report)

print('PASS: split native and Rust bootstrap prefixes select a valid stage0 plan')
print('PASS: an unpinned Rust bootstrap compiler is rejected')
