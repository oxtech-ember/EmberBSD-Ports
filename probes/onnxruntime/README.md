# ONNX Runtime for EmberBSD

Install the [runtime package](../../pkgsrc/local-ai/onnxruntime) in the selected
SDK target. The package includes a CPU provider and enables WebGPU by default.
The WebGPU plugin uses [Dawn](../../pkgsrc/graphics/dawn) with Vulkan.
Disable the `webgpu` package option to build the CPU-only package.

Use the configuration for the existing target sysroot. The package
selection below leaves that sysroot in place. The separate `--target`
option also requests installation of a sysroot.

```sh
ember-sdk --config "$SDK_CONFIG" install --package local-ai/onnxruntime
```

Use the same Ports recipe for source builds on native and cross hosts.
The [build guide](../../README.md) describes the shared pkgsrc export.
The native compiler for ONNX schemas belongs to [ONNX](../../pkgsrc/local-ai/onnx).
The runtime regenerates its FlatBuffers headers with the SDK host tool.
The build requires Python. The installed C and C++ APIs run without it.
See [source and patch provenance](PROVENANCE.md).

## Installed clients

Installed consumers use `find_package(onnxruntime 1.32.0 EXACT CONFIG REQUIRED)`
or `pkg-config libonnxruntime`. The installed file is `libonnxruntime.pc`;
its internal `Name: onnxruntime` field does not change the module filename.
C applications include `onnxruntime_c_api.h`;
C++ applications include `onnxruntime_cxx_api.h`. Build against the installed
headers and shared library. The build tree is not a supported application SDK.
The standalone [C/C++ CPU example](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/ai/onnx-cpu)
uses these interfaces with a small independently generated ONNX graph.

The [AI/audio consumers](../ai-engines/README.md) use the installed package.
See [validation](VALIDATION.md) for the model producer, C and C++ clients,
and WebGPU loader test.

The installed contracts build independently from the runtime build tree:

```sh
cmake -S probes/onnxruntime/tests -B /absolute/new-contract-build \
  -Donnxruntime_DIR=/usr/pkg/lib/cmake/onnxruntime
cmake --build /absolute/new-contract-build
ctest --test-dir /absolute/new-contract-build --output-on-failure
```

Set `ONNX_TEST_DATA` to a directory with `silero_vad.onnx` and `test.wav`
to include the existing Silero compatibility contract. Obtain these unchanged
files from [the pinned model archive](model-sources.tsv) and verify their
[asset hashes](../ai-engines/models.tsv). Preserve its original MIT license.
The model is separate from the runtime package.

CPU inference does not establish model accuracy, real-time performance,
physical-board support or accelerator operation. The validation record
states the exact model contracts, analysis coverage and platform boundaries.

## Constructor compilation regression

The full source control requires Ruby, the configured cross-build directory,
the unmodified pinned runtime source and the same compiler/sysroot. It uses
the actual production compilation database and canonical patch. It requires
the original GCC16 constructor diagnostic and a successful patched compile.

```sh
ruby probes/onnxruntime/check-selector-registry.rb \
  /absolute/cross-work/build/compile_commands.json \
  /absolute/unmodified-onnxruntime-1.32.0 /absolute/new-regression-results
```

The helper preserves the source tree and all original warning flags. It
checks that the public class declaration remains unchanged. This verifies
construction and compilation; it does not execute MatMulNBits inference.

## Target acceptance driver

`run-target.sh PACKAGES TESTS NEW_RESULTS` runs on AArch64 EmberBSD with
pkgtools and the matching libc++ runtime already present. It requires a fresh
results directory and no installed ONNX Runtime package. It installs the
selected runtime archive, checks inference and errors, removes the
package, reinstalls it and compares the results. Preserve its output.

Install the example's C and C++ programs under `/usr/pkg/bin` first. Their
`$ORIGIN/../lib` path must refer to the installed runtime. `ONNX_APP_PREFIX`
can select another application prefix. Do not move these installed programs
to an unrelated test directory without preserving their library layout.

Prepare `TESTS` from the public sources and the same compiler/sysroot:

| Inputs | Source |
| --- | --- |
| `check-onnx-csv`, `onnx-thread-lifecycle`, `models/tiny-mlp.onnx`, `models/malformed.onnx` | The Examples `ai/onnx-cpu` build |
| `onnx-pkgconfig-c` | The complete example `inference.c`, compiled with `pkg-config libonnxruntime` |
| `onnx-contract`, `onnx-affinity-contract`, `silero-contract` | The installed [contract build](tests/CMakeLists.txt) |
| `posix-thread-baseline`, `posix-thread-patched` | The [actual-source POSIX controls](tests/posix-thread/README.md) |
| `onnx-header-reason-c`, `onnx-header-reason-cxx` | The [installed header controls](tests/header-reason/README.md) |
| `onnx-header-reason-cxx-baseline` | The same C++ ABI source compiled with pristine pinned headers |
| `onnx-upstream-controls` | The [selected unchanged upstream tests](tests/upstream/README.md) |
| `float16-baseline`, `netbsd-cpu-source-contract` | The existing AI-engine source controls, with pristine BFloat16 and patched NetBSD CPU headers |
| `silero/silero_vad.onnx`, `silero/test.wav` | The verified optional MIT fixture described above |

Give test-only target programs an explicit `/usr/pkg/lib` and libc++ runtime
search path when copying them out of their build directories. Keep the
independent CSV checker free of an ONNX Runtime dependency. The driver checks
the real loaded libraries before inference and rejects build-host paths.
