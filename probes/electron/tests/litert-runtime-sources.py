#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
"""Check LiteRT sources in the prepared Chromium graph before the V8 link."""
import argparse
from pathlib import Path
import re

parser = argparse.ArgumentParser()
parser.add_argument('--source', type=Path, required=True, help='prepared Chromium src directory')
parser.add_argument('--litert-source', type=Path, required=True, help='selected LiteRT source from Ports')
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


# Use the model source list that LiteRT builds. A partial list only fails
# when the host V8 snapshot generator pulls in the model implementation.
model = 'src/litert/core/model/'
build = (args.litert_source / 'litert/core/model/BUILD').read_text()
target = re.search(r'(?ms)^cc_library_with_testonly_vis\(\s*name = "model",\s*srcs = \[(.*?)\]', build)
assert target is not None, 'cannot find the LiteRT model sources'
units = re.findall(r'"([^"]+\.cc)"', target[1])
assert 'model.cc' in units and 'subgraph_call_graph.cc' in units, units
sources('litert_core', model + 'model.cc', [
    'src/litert/core/litert_options_encoder.cc',
    *(model + unit for unit in units),
])
sources('litert_runtime', 'src/litert/runtime/compiled_model.cc', [
    'src/litert/runtime/model_buffer_writes.cc',
])
delegate = 'src/tflite/delegates/xnnpack/'
section = sources('tflite', delegate + 'xnnpack_delegate.cc', [delegate + 'qsa_delegate_kernel.cc'])
assert re.search(r'if \(build_tflite_with_xnnpack\) \{[^{}]*$', section)
print('PASS: LiteRT core, runtime and conditional XNNPACK sources')
