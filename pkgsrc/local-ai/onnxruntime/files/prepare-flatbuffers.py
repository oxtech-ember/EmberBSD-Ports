#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Regenerate ORT's checked-in FlatBuffers C++ bindings with the SDK host flatc."""

import pathlib
import subprocess
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: prepare-flatbuffers.py ONNXRUNTIME_SOURCE HOST_FLATC")

source = pathlib.Path(sys.argv[1])
schema_dir = source / "onnxruntime/core/flatbuffers/schema"
flatc = pathlib.Path(sys.argv[2]).resolve(strict=True)
adapter_dir = source / "onnxruntime/lora/adapter_format"
for directory in (schema_dir, adapter_dir):
    subprocess.run(
        [
            sys.executable,
            str(directory / "compile_schema.py"),
            "--flatc",
            str(flatc),
            "--language",
            "cpp",
        ],
        check=True,
    )

# ORT wraps the FlatBuffers header to apply its compiler diagnostic settings.
for path in (
    schema_dir / "ort.fbs.h",
    schema_dir / "ort_training_checkpoint.fbs.h",
    adapter_dir / "adapter_schema.fbs.h",
):
    content = path.read_text()
    generated_include = '#include "flatbuffers/flatbuffers.h"'
    wrapped_include = '#include "core/common/flatbuffers.h"'
    if content.count(generated_include) != 1:
        raise SystemExit(f"unexpected generated FlatBuffers include in {path}")
    path.write_text(content.replace(generated_include, wrapped_include, 1))
