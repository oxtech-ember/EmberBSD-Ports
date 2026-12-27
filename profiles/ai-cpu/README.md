# Local AI CPU packages

This profile provides llama.cpp and whisper.cpp execution tools through the
[canonical pkgsrc recipes](../../pkgsrc/local-ai). The recipes own release
versions. Models are separate assets.

The [GCC16 cross profile](cross/README.md) builds llama.cpp on Linux for an
EmberBSD AArch64 sysroot. The 0.6.0nb1 target passed installation, removal, reinstallation, text
generation and loopback HTTP completion on 2026-10-14 in QEMU TCG.
The package checks two GGML metadata allocations before dereference.
See the [validation record](cross/validation.md) for source hashes, tests,
memory checks and the exact VM boundary.

The [Whisper cross path](cross/whisper.md) uses GCC16 and the canonical whisper.cpp recipe.
Its [2026-10-15 validation](cross/whisper-validation.md) covers an installed
tiny-model transcription, parsed JSON timestamps, output failures and the
package removal/reinstallation cycle in EmberBSD AArch64 QEMU. It includes
fixed-header, allocator and CLI memory regressions.

Historical native validation of llama.cpp 0.6.0 and whisper.cpp 1.9.4 on 2026-10-06: EmberBSD/NetBSD 11.0, AArch64, UTM VM, 4 virtual CPUs,
4 GiB guest RAM, GCC 12.5.0, CMake 4.3.3, Ninja 1.13.2. Both packages were
built, installed together, exercised with real models, removed, reinstalled,
and checked with `pkg_admin`. Those historical releases required no upstream source patches.

| Package | Executables |
| --- | --- |
| `llama-cpp` (name from the recipe build graph) | `llama-cli`, `llama-completion`, `llama-server`, `llama-bench`, `llama-quantize` |
| `whisper-cpp` (name from the recipe build graph) | `whisper-cli`, `whisper-bench`, `whisper-quantize` |

The initial recipes intentionally install execution tools, not a public C/C++
development ABI. Each executable contains its engine's bundled GGML. They do
not install competing `libggml` files. On the tested system, runtime linkage
requires libc, libm, libpthread, libstdc++, and libgcc_s. The GCC16 build uses
`/usr/pkg/gcc16/lib/libstdc++.so.7` and `libgcc_s.so.1` from the matching toolchain.

Both current engines report bundled GGML 0.26.0, with identical public GGML
headers. The executable-only recipes retain their private static engine
archives. A shared development ABI and common shared GGML provider have not
been validated. No parallel shared GGML libraries enter the installation.

## Build with pkgsrc

Build natively on the target OS/architecture. Install the C/C++ toolchain,
Git, CMake, Ninja, and pkg_tools first. Git is needed to prepare the source
tree; curl is needed for the separate model example. Both recipes require GCC 16.2.
Use the [development toolchain profile](../development-toolchain/README.md)
to prepare that compiler. pkgsrc resolves other
build dependencies normally and may request administrator access to install
them. Keep enough disk space for the full pkgsrc checkout and working copy.

```sh
git clone https://github.com/oxtech-ember/EmberBSD-Ports.git
cd EmberBSD-Ports
git submodule update --init --depth 1 upstream/pkgsrc
work=/var/tmp/emberbsd-ai-build
mkdir "$work"
# Provide a verified source-data export at "$work/pkgsrc". See the root README.
mkdir "$work/work" "$work/distfiles" "$work/packages"
cat > "$work/mk.conf" <<EOF
.if defined(BSD_PKG_MK)
WRKOBJDIR= $work/work
DISTDIR= $work/distfiles
PACKAGES= $work/packages
MAKE_JOBS= 2
CMAKE_GENERATOR= ninja
.endif
EOF
make -C "$work/pkgsrc/local-ai/llama-cpp" MAKECONF="$work/mk.conf" package
make -C "$work/pkgsrc/local-ai/whisper-cpp" MAKECONF="$work/mk.conf" package
```

Use an absolute, unused work directory without whitespace. Keep paths in
`mk.conf`: command-line-only settings can be lost when pkgsrc invokes `su` for
dependency installation. The helper refuses an existing destination or a
submodule revision that differs from the recorded Git link. It exports the
pinned upstream tree and adds every local category, including `local-ai/`; it does not resolve dependencies,
download application sources, or maintain an installed-package database.

The [pkgsrc submodule](../../upstream/pkgsrc) pins the `pkgsrc-2026Q3` base.
EmberBSD supplies both C++ recipes. Upstream `databases/py-whisper` provides
a separate Python package.

## Install and remove

Set `STATE` to the retained SDK selected-build state. It must contain both
recipes in its package graph. Use a separate prefix and package database:

```sh
set -eu
STATE=/absolute/selected-build-state
mkdir "$work/runtime" "$work/pkgdb"
python3.15 -B scripts/graph-packages.py "$STATE" local-ai/llama-cpp local-ai/whisper-cpp > "$work/ai-packages"
{ read -r LLAMA_PATH LLAMA_PKGNAME; read -r WHISPER_PATH WHISPER_PKGNAME; } < "$work/ai-packages"
test "$LLAMA_PATH" = local-ai/llama-cpp && test -n "$LLAMA_PKGNAME"
test "$WHISPER_PATH" = local-ai/whisper-cpp && test -n "$WHISPER_PKGNAME"
pkg_add -K "$work/pkgdb" -p "$work/runtime" \
  "$work/packages/All/$LLAMA_PKGNAME.tgz" \
  "$work/packages/All/$WHISPER_PKGNAME.tgz"
pkg_admin -K "$work/pkgdb" check llama-cpp whisper-cpp
```

Use `$work/runtime/bin` as `AI_BIN` in the
[independent model example](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/ai/local-inference).
Remove this installation with:

```sh
pkg_delete -K "$work/pkgdb" "$LLAMA_PKGNAME" "$WHISPER_PKGNAME"
```

For a normal system installation, an administrator uses `pkg_add` without
the isolated prefix/database flags. The package installs under `/usr/pkg`.
No service starts automatically. Binary packages must match the target OS
and architecture. This profile does not configure a pkgin repository or
establish a signed binary release channel.

## Source and build policy

- llama.cpp source identity and checksums are recorded by the [canonical recipe](../../pkgsrc/local-ai/llama-cpp).
- whisper.cpp revision: `96ec4d9823e9d0211944172da35f9f29134af990`.
- Upstream GitHub archives are checked by pkgsrc `distinfo`; SHA256 and source
  identity are also recorded in each package's installed `SOURCE` file.
- `GGML_NATIVE=OFF`; AArch64 targets `armv8-a`. OpenMP, GPU backends, external
  BLAS, KleidiAI, and runtime backend loading are disabled in this baseline.
- llama's UI build/download, HTTPS support, and subprocess features are
  disabled. The demonstrated HTTP service binds to loopback.
- whisper's model download, FFmpeg, SDL2, Core ML, and OpenVINO options are
  disabled. The example uses a local 16-bit, 16 kHz mono WAV fixture.
- These build targets required no Python or JavaScript build step. Upstream
  conversion scripts and optional features can have different dependencies.
- Engine and bundled component notices are installed under
  `share/licenses/{llama-cpp,whisper-cpp}/`.

## Validation boundary

With two inference threads, SmolLM2-135M-Instruct Q4_K_M generated text and
served a loopback completion; multilingual Whisper tiny transcribed the
upstream JFK sample. Both executables ran from an isolated pkg_tools install.
See the example for exact asset identities, commands, and observed timings.

This establishes CPU execution in the specified VM. Physical ARM64 boards,
RISC-V, GPU/NPU acceleration, microphone capture, image analysis, speech
synthesis, and a C+Lua agent have not been validated by this profile.
The VM's network remained available; the inference commands used local model
files and a loopback HTTP connection. A physical disconnected-device trial
is a separate acceptance step.

The [local-document example](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/ai/local-knowledge)
extends this same installed engine with SQLite FTS5 retrieval and a model-selected
verbatim quotation. On 2026-10-07 the AArch64 VM produced an actual grounded
answer using one CPU thread. The application rejects missing evidence, forged
source IDs and quotes absent from retrieved documents. This is extractive QA,
not a general quality benchmark or a separate engine package.
