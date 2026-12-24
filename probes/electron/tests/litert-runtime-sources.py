#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
"""Check LiteRT sources in the prepared Chromium graph before the V8 link."""
import argparse
from pathlib import Path
import re

parser = argparse.ArgumentParser()
parser.add_argument('--source', type=Path, required=True, help='prepared Chromium src directory')
args = parser.parse_args()
gn = (args.source / 'third_party/litert/BUILD.gn').read_text()


def sources(target, anchor, required):
    start = gn.index('tflite_static_library("' + target + '") {')
    offset = gn.index('"' + anchor + '"', start)
    # Keep the translation units in the same conditional sources list.
    prefix = gn[start:offset]
    assert 'tflite_static_library(' not in prefix[1:]
    block = gn[gn.rindex('[', start, offset):gn.index(']', offset)]
    for name in required:
        entry = '"' + name + '"'
        assert entry in block and gn.count(entry) == 1, name
    return prefix


sources('litert_core', 'src/litert/core/model/model.cc', [
    'src/litert/core/litert_options_encoder.cc',
    'src/litert/core/model/subgraph_call_graph.cc',
])
sources('litert_runtime', 'src/litert/runtime/compiled_model.cc', [
    'src/litert/runtime/model_buffer_writes.cc',
])
delegate = 'src/tflite/delegates/xnnpack/'
section = sources('tflite', delegate + 'xnnpack_delegate.cc', [delegate + 'qsa_delegate_kernel.cc'])
assert re.search(r'if \(build_tflite_with_xnnpack\) \{[^{}]*$', section)
print('PASS: LiteRT core, runtime and conditional XNNPACK sources')
