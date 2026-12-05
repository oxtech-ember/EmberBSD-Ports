#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
# Origin: EmberBSD (AI-assisted).
"""Check Rust std package target and explicit compiler selection with bmake."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

p = argparse.ArgumentParser()
for name in ('ports', 'pkgsrc', 'make', 'makeconf', 'make-module-dir', 'host-prefix'):
    p.add_argument('--'+name, type=Path, required=True)
p.add_argument('--sdk-source', type=Path, default=Path('/sdk'))
a = p.parse_args()
env = dict(os.environ, PATH=str(a.host_prefix/'bin')+':'+str(a.host_prefix/'sbin'), MAKECONF=str(a.makeconf))
common = ['OPSYS=Darwin', 'USE_CROSS_COMPILE=no', f'EMBERBSD_SDK_SOURCE={a.sdk_source}',
          'EMBERBSD_RUST_COMPILER_PREFIX=/compiler', 'EMBERBSD_RUST_TARGET_SYSROOT=/sysroot',
          'EMBERBSD_RUST_MACOS_SDK=/macsdk', 'EMBERBSD_RUST_MACOS_MINIMUM=26.0',
          'EMBERBSD_RUST_LOCK_ROOT=/locks', 'EMBERBSD_RUST_LINK_CONTEXT=/context',
          'WRKDIR=/work']
def query(package, options=()):
    recipe = a.ports/'pkgsrc/lang'/package/'Makefile'
    cwd = a.pkgsrc/'lang'/package
    argv = [str(a.make),'-m',str(a.make_module_dir),'-f',str(recipe),*common,*options,
            '-V','${RUST_STD_TARGET}','-V','${RUST_TARGET_TRIPLE}','-V','${PKG_FAIL_REASON}',
            '-V','${STD_OUTPUT}','-V','${_EMBERBSD_RUST_STD_PRODUCER}']
    r = subprocess.run(argv,cwd=cwd,env=env,text=True,capture_output=True,check=True)
    return r.stdout.splitlines()
producer = a.pkgsrc/'lang/rust-bin/files/target-std/llvm-producer.py'
for package, target, triple in (('rust-std-x86_64-netbsd','amd64','x86_64-unknown-netbsd'),
                                ('rust-std-aarch64-netbsd','aarch64','aarch64-unknown-netbsd'),
                                ('rust-std-wasm32-wasip1','wasm32-wasip1','wasm32-wasip1')):
    rows = query(package)
    expected_output = ('/work/dist-extract/rust-std-1.100.1-' + triple +
                       '/rust-std-' + triple + '/lib/rustlib/' + triple)
    assert Path(rows[4]).resolve() == producer.resolve(), rows
    assert rows[:2] == [target,triple] and not rows[2] and rows[3] == expected_output, rows
subprocess.run([sys.executable, '-B', str(producer), '--help'],
               env=env, capture_output=True, check=True)
rows = query('rust-std-x86_64-netbsd',['EMBERBSD_RUST_TARGET_COMPILER_FAMILY=gcc'])
assert 'supports Clang only' in rows[2], rows
rows = query('rust-std-aarch64-netbsd',['EMBERBSD_RUST_TARGET_COMPILER_FAMILY=gcc'])
assert 'requires EMBERBSD_RUST_GCC_REASON' in rows[2], rows
print('all LLVM targets, shared producer import, and explicit GCC refusal: PASS')
