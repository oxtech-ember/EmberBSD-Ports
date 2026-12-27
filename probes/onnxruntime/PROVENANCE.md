# ONNX Runtime source and patch provenance

The official stable release **1.32.0**, published on **2026-11-13**, is pinned
at revision `fab30a46491a40f5e4c968b80e8a59acbbb91b53`.
The [release](https://github.com/microsoft/onnxruntime/releases/tag/v1.32.0)
archive SHA256 is
`8bb6dde72d89509b8c014a440bf113505d86af99e8f143da3de1a3feb8132561`.
The primary source license is MIT, Microsoft Corporation and contributors.
The installed `ThirdPartyNotices.txt` preserves the upstream third-party
attribution. Original source copyright and SPDX identifiers are unchanged.
The [package recipe](../../pkgsrc/local-ai/onnxruntime) owns source selection,
checksums, options, local patches, schema generation and license installation.
The [ONNX package](../../pkgsrc/local-ai/onnx) uses the native Protobuf
compiler to generate model types. It exports shared ONNX and ONNX Proto
libraries that use the full Protobuf runtime. The host FlatBuffers compiler
generates the runtime, training checkpoint and LoRA adapter headers.

The [Dawn package](../../pkgsrc/graphics/dawn) owns the Vulkan backend and
its platform changes. The WebGPU plugin uses its C++ headers and shared
libraries. Ports also provides Eigen, Abseil, RE2, date, Boost.Mp11, SafeInt,
Microsoft GSL and JSON for Modern C++. The installed notices cover header
code and retain the original licenses and upstream attributions.

## Existing model compatibility fixture

[model-sources.tsv](model-sources.tsv) pins the unchanged Silero VAD 6.2.3
archive for the existing AI/audio consumer regression. The model and WAV
hashes remain in the [original asset manifest](../ai-engines/models.tsv).
The original MIT license and Silero Team copyright accompany the fixture.
The model and recording are downloaded separately; they are not included
in the runtime package. This checks compatibility with the common runtime
upgrade. It does not add another inference engine or claim speech accuracy.

## Canonical local adaptations

The [package patch directory](../../pkgsrc/local-ai/onnxruntime/patches)
is the single current owner. Its patches are local, AI-assisted EmberBSD
adaptations. They have not been submitted or accepted upstream.
Patched files retain their original licenses. The POSIX `env.cc` and common
threadpool sources retain their TensorFlow Apache-2.0 notices and Microsoft
portions. The other patched sources retain their MIT notices. The added
NetBSD CPU helper is MIT.

- `patch-c-api-unknown-reason` replaces the C header's undefined signed shift
  with the defined signed minimum expression `(-2147483647 - 1)`. It preserves
  the existing C++ signed enum value, underlying `int`, size, alignment, and
  containing layout. The `uint32_t` API mask remains `0x80000000`. It does not
  change any API struct, function pointer, or API version. The strict C17 and
  C++20 [header controls](tests/header-reason) compare the installed interface.
- `patch-mlas-guard-pages` keeps the MLAS test guard pages inaccessible while
  declaring future read/write permissions with NetBSD `PROT_MPROTECT`.
  PaX otherwise rejects the later data-page commit. The POSIX allocation
  check uses `MAP_FAILED` and stops before `mprotect` on allocation failure.
  This changes only the upstream MLAS test header. It does not change the
  runtime library or disable guard pages, PaX, or any transpose test.
  The [guard controls](tests/mlas-guard) compare the real mapping calls and
  prove the allocation-failure path stops before protection changes.
- `patch-netbsd-affinity` uses NetBSD's allocated `cpuset_t` and
  `pthread_setaffinity_np`. It checks allocation, CPU IDs and operation errors,
  preserves error logging and destroys the CPU set.
- `patch-netbsd-thread-id` uses `_lwp_self()` for logging thread IDs.
  The public logging API and other platforms keep their existing behavior.
- `patch-netbsd-cpu-id` reads NetBSD's `_lwp_ctl()` communication area.
  Failure reports the existing unknown/error value, `-1`.
- `patch-common-providers` requires installed CMake targets and the common
  SafeInt header. Missing dependencies stop configuration.
- `patch-protobuf-36` adapts the runtime to the current Protobuf API.
- `patch-netbsd-device-discovery-cmake` selects the NetBSD device helper.
- `patch-cpu-fused-helper` retains the existing CPU FP16 Conv activation
  helper when contrib operators are disabled. It does not register contrib
  operators. Strict final linking remains enabled.
- `patch-posix-thread-attributes` destroys initialized POSIX thread
  attributes after thread creation. It preserves the creation status and
  fixes the same owned-resource lifetime on success and failure paths.
- `patch-posix-thread-errors` reports the error value returned by the POSIX
  thread API. These functions return their error directly; reading unrelated
  `errno` could report the wrong cause for attribute or thread creation errors.
- `patch-static-selector-registry` constructs the MatMulNBits selector registry
  with a file-local free function. Calling a nonstatic member before base
  construction completes violates C++ construction rules, even when the
  factory does not read object state. The existing public const member
  delegates to the same factory. Its signature and the class layout remain
  unchanged. With the actual GCC16 AArch64 `-O2 -Werror` flags, the full
  translation unit reports `maybe-uninitialized` before the patch and
  compiles after it.
  This corrects a construction-phase defect.

See [validation](VALIDATION.md) for the scope of the installed API checks.
