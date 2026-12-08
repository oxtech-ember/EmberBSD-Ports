# Dawn source bundle

The ONNX Runtime 1.32.0 `cmake/deps.txt` pins Dawn
`v20261013.193955` (SHA-1 `f62c128edcc33e0ba6b090d6550db10c4f237a42`).
`dawn-sources.json` identifies that archive and the 19 source trees selected
by Dawn's `tools/fetch_dawn_dependencies.py` from that version's `DEPS`.
Each source is downloaded from its upstream repository at the exact commit.

Chromium's generated git archives include varying timestamps. For each of
those inputs, the manifest therefore pins a SHA-256 of its sorted regular
files: `path`, NUL, normalized mode (`644` or `755`), NUL, SHA-256 of file
contents, newline. The assembly tool rejects unexpected members, duplicate
paths, and a different tree hash. It writes sorted Dawn files followed by
the manifest's dependency trees, with fixed ownership, mode and timestamps.
The bundle contains the upstream source trees, including licenses and binary
fixtures used by upstream tests and benchmarks. The assembler excludes Git
metadata and macOS AppleDouble files. The bundle uses
POSIX PAX for long paths; package extraction requires the native Ports bsdtar
reader selected by pkgsrc.

From this directory, using the selected native SDK Python:

```sh
python3 assemble-dawn.py --inputs /path/to/dawn-inputs \
    --output /path/to/ort-dawn-v20261013.193955-sources.tar.gz --fetch
```

Run the assembly regression with the selected native Ports Python and bsdtar:

```sh
/path/to/native-prefix/bin/python3 test-assemble-dawn.py \
    --bsdtar /path/to/native-prefix/bin/bsdtar
```

The expected bundle SHA-256 is
`b57721897df20e16337f560c90fbd5163fd088f6304ba6d317b3d2cf927335c6`.
The source bundle is published in the [pinned release](https://github.com/oxtech-ember/EmberBSD-Ports/releases/tag/onnxruntime-dawn-v20261013.193955).
The package Makefile uses that release asset URL.
Normal package builds verify the published bundle with `distinfo` and do not
fetch submodules or run this assembler.

The previously used local bundle contained AppleDouble files and a Windows-only
DirectX checkout with CRLF differences from the pinned upstream source. The
new bundle uses upstream bytes; a package build and target acceptance are
separate from assembly validation.

The Ports adaptation disables extended mapped buffer usages on NetBSD RADV
`1002:15d8` and selects non-device-local host-visible memory for mappable
allocations on that adapter. This avoids the observed unreliable directly
mapped device-local path; it does not establish or repair its underlying
Vulkan/OS cause. On amd64, the CPU and WebGPU Add tests each returned the
expected 921,600 values on both runs with ONNX Runtime 1.32.0.
