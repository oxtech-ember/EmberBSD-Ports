# Electron runtime probe for NetBSD (E12 Ember Browser)

Goal: run Ember Browser, based on Blanc v1.46.0, on EmberBSD.
The application uses Electron and needs the native Electron runtime.

## Update in progress

The recipe selects Electron 45.7.0 (`e3346b5878e1ca426eb1b5d3ea235584d8eb694c`), Chromium 156.0.8078.129 (`1a2e4e6fe632976b81792a677a258fff32de7c05`) and Node.js 24.23.0 (`77ab945455a12bfcef0b1dc6c4a0b1dc6c76cee5`). Electron 45.7.0 applies the upstream backports from [PR 56260](https://github.com/electron/electron/pull/56260). Target build and execution use the provider versions selected by the Ports producer. The 45.2.1 results below describe that earlier release.

## Previous source pins (45.2.1)

| Component | Pin | Source |
|---|---|---|
| Electron | 45.2.1 (`f81ca3d4f09f57667238120adacb01239d5ecd89`) | GitHub tag `v45.2.1` |
| Chromium | 156.0.8078.75 (`861389936bf33ea77529ee5dcc0605e68f6bb620`) | Electron `DEPS` |
| Embedded Node.js | 24.22.1 | Patched Electron `DEPS` |
| Chromium host Node.js | 26.13.0 | Common Node provider |
| Blanc | 1.46.0 (`6479ed3a314e4fd6219b8de1598bacffa78b4d7c`) | GitHub tag `v1.46.0` |

Electron's `DEPS` graph is the Chromium source of record. Do not substitute the
pkgsrc `.47` archive. Chromium sources require `gclient`; the older archive does
not match Electron's pinned revision.

| Distfile | Size | SHA256 |
|---|---:|---|
| `v45.2.1.tar.gz` | 20,344,442 | `7c788efc441297679411e880898412081bd71ede37671e0c48c45322e9a1de38` |
| `node-v24.22.1.tar.xz` | 57,669,336 | `4f5379796280cdaeb0c2f358fd04b6a16cc4fb7dfa83b5a8c91a9d963b435231` |
| `v1.46.0.tar.gz` | 455,374,236 | `cdba222bb036eee845716371d7d7aa3f66369bbfd4a40d11951e47d3f6a1f166` |

The recipe backports the twelve source and build changes from Electron
[PR 55162](https://github.com/electron/electron/pull/55162), commit
`7b338a67ff07a12a60fe40059d2e67a39dbb4b3a`. It selects Node.js 24.22.1 and
keeps the Chromium pin. All 64 Node patches apply with full context to Node
commit `ce7aaf1cee78b8cf0ce17364260535c418d3ed26`.

The backport omits the upstream change that disables
`parallel/test-crypto-random-cache-snapshot`. That test uses the standalone Node
snapshot CLI. Electron creates its embedded Node environment through a different
path. Retain the test and the cache-reset fix. Entropy separation across Electron
snapshot restores still requires a runtime check.

Node's GN build selects Chromium's Brotli targets and bundled c-ares 1.34.9.
Chromium's Brotli source pin `cfa184a997ac19454d5a3ae97f6d600aac2445a6`
contains upstream fix `0ed4268a4401abcb4472096340477cf4af7d1a2b`. The two
affected files equal the fixed Node 24.22.1 files. Source checks do not establish
runtime security acceptance. Verify the actual target dependencies during GN
and build acceptance.

## Target contract

On Darwin the Electron CA renderer requires a macOS 14.0 or newer deployment
target. Its source uses AVSampleBufferDisplayLayer's renderer API, introduced
in macOS 14; the build controller rejects lower minimums.

- Build on the developer host. Cross-compile all target objects for
  `aarch64--netbsd` or `x86_64--netbsd` with the shared Clang/LLVM toolchain
  and a matching EmberBSD sysroot and runtime. GN names these CPUs `arm64`
  and `x64`. GCC is an explicit platform alternative, never a retry fallback.
- Select host and target tools independently through the SDK.
  Native C/C++ generators use the selected native prefix. Target objects use
  the target compiler, sysroot and runtime. Do not select a host compiler
  through target `CC`/`CXX` or ambient PATH. A family change does not establish
  C++ ABI, builtins or unwinder compatibility.
- Enable Linux-conditioned Chromium source dependencies only to fetch their
  shared code. Do not use a Linux sysroot or Linux target objects.
- Adapt the `chromium-nb` and Electron patch sets to the exact Chromium pin.
  Record the overlay revision and every required drift fix.
- Keep Electron's Chromium sandbox enabled. Do not replace Chromium or Electron
  with another browser engine.

## Current status

- Electron 45.2.1 uses its pinned Chromium source and the common prepared
  Node/V8 sources selected by the recipe.
- The pkgsrc Chromium baseline is 156.0.8078.47 with `chromium-nb` 154.0.
  The [ordered BSD overlay audit](../../pkgsrc/devel/electron44/bsd-overlay.md) uses the complete
  acquired Git graph after Electron's upstream patches. Five recipe-owned
  adaptations allow 1,632 patches to apply sequentially with zero fuzz in a
  separate source fixture. One dialog patch is superseded by Electron's
  disabled dialog code; eight patches belong to separate GN/Rollup host tools.
  The overlay audit is source preparation evidence, not target execution.
- Electron 45.2.1 for amd64 has completed the Clang cross-build, normal pkgsrc
  package creation and isolated host-rooted install/delete/reinstall. Target
  execution, GUI, complete ABI and hardware acceptance remain pending.
- Ember Browser has a prepared ASAR from Blanc 1.46.0 sources. Target
  application and ordinary package acceptance remain pending.
- The application recipe builds an ASAR from an explicit source allowlist and
  the installed common JavaScript providers projected from the pkgsrc graph.
  The three roots are Ghostery, Readability and DOMPurify. The shared projection
  verifies package ownership, dependency and peer ranges against Electron 45.2.1.
  The common ASAR packer remains a host build tool, outside the application.
  The controller uses the selected CPython 3.15, Node.js 26.13.0 and SDK API 1.
  The archive does not contain an Electron executable.
- The Blanc source patches select an explicit NetBSD capture descriptor. It
  uses the existing generic Electron/DOM/WebRTC broker, preload and helper.
  All nine runtime and fourteen shared permission hashes remain unchanged.
  A causal host Node24 test fails with `Unsupported capture platform` before
  the change; the patched source passes all 76 focused capture tests. This
  verifies source dispatch and locks. It does not verify native Electron
  startup or NetBSD media capture. Changes to these generic files require
  impact review for Windows and NetBSD.

## Electron source preparation

The recipe-owned [source preparer](../../pkgsrc/devel/electron44/source-preparation.md) verifies a
clean pinned Electron checkout, applies its complete recipe-local patch series
in order and creates an unmanaged `.gclient` with immutable Chromium and Node
pins. Its companion uses the pinned upstream gclient to acquire the Git-only
graph and retain selected CIPD/GCS declarations and LFS object inputs as pending.
A further recipe stage checks every selected patch repository before invoking
Electron's upstream patch CLI. No hooks run. The remaining assets, BSD overlay
and GN integration are necessary before building. The next source stage uses
[one ordered series](../../pkgsrc/devel/electron44/files/source-series.json) for the BSD layer and
all subsequent Ports patches; see the source preparation contract.

## Electron runtime packaging

The [runtime staging contract](../../pkgsrc/devel/electron44/runtime-packaging.md) describes the
ordinary pkgsrc producer and bounded ZIP staging helper. Cross-build, package
creation and isolated host-rooted install/delete/reinstall have passed; target
execution, GUI, complete ABI and hardware acceptance remain pending.

## Ember Browser application package

The pkgsrc export stage (`scripts/pkgsrc-export-stage.py`) carries the shared Electron and Blanc recipes from
`pkgsrc/devel/electron44` and `pkgsrc/www/blanc`. Select the
common Clang cross configuration and matching target runtime, or an explicit
GCC platform profile. Fetch and checksum need no selected Node, Python or SDK
source. Extraction requires `EMBERBSD_CROSS_BUILD_PYTHON` set to the selected
host CPython 3.15 executable and `EMBERBSD_SDK_SOURCE` set to an absolute SDK
API 1 source directory. Build and test use the native `lang/nodejs` tool dependency.
The recipe selects `TOOLBASE/bin/node` and passes the same native prefix to the SDK. The shared SDK `load_host_prefix`
selects Node and Python without requiring a compiler, checks native CPU,
symlink containment and script interpreters, and supplies the prefix-only child
PATH. The explicit Node path and the running Python must match that selection.
Source extraction does not require a native prefix. The standard pkgsrc phase
hooks validate these inputs; direct `do-extract`, `do-build` and `do-test` calls
retain the same checks. The controller checks the SDK API, module origin and
interpreter versions.

The recipe fetches the upstream source archive and extracts only allowlisted
files. Its runtime JavaScript comes from installed common Ports providers; no
NPM installation or application-local downloader runs. The SBOM records each
provider's package origin and source metadata. The package selects Electron
45.7.0 and accepts versions from 45.7.0 through the end of the 45.x series.
Blanc 1.56.0 specifies `^45.5.0` for development. The ASAR retains
upstream notices while excluding reserved product artwork. NetBSD uses system
package updates; upstream-only sync, handoff and usage telemetry remain gated.

The package name is `ember-browser`; its command is `ember-browser` and its
desktop entry is `org.emberbsd.browser.desktop`. The derivative keeps the
upstream notices and uses its own identity and artwork.

The wrapper selects Electron's packaged application policy. It leaves sandbox
flags unchanged. NetBSD self-updates are disabled because pkgsrc owns updates.
The upstream license notices and the dependency license texts remain installed.
The unfiltered upstream source archive
retains reserved artwork and third-party imagery and is not mirrored by this
recipe.

`probes/electron/tests/blanc-source-phases.py --help` describes the source-phase regression.
It uses a real pkgsrc export and explicit make tools/configuration, checks that
the upstream distfile is exposed without build inputs, and verifies the consuming
phases reject missing tools. With `--distdir` it runs normal cached `fetch` and
`checksum`, including a corrupted-input case. The optional
`--baseline-recipe` reproduces the previous global metadata failure. These
checks do not build an ASAR or qualify the target runtime.
The package-controller suite also uses the real SDK loader to reject missing
or escaped tools, foreign CPU images and external script interpreters. Its
selection fixtures use native Python binaries as Node stand-ins; separate
JavaScript cases execute the selected Node against staged common providers and
check js-yaml CLI behavior plus semver/debug/ms APIs. A real child process
checks that the selected PATH cannot discover a system shell. Run these
controls with the prepared source and cached archives:

```sh
"$HOST_PREFIX/bin/python3.15" -B -I -S \
  pkgsrc/www/blanc/files/test_blanc_package.py \
  --sdk-source "$SDK_SOURCE" --source "$BLANC_SOURCE" \
  --distdir "$DISTDIR/e12-electron" --host-prefix "$HOST_PREFIX" \
  --node "$HOST_PREFIX/bin/node" \
  --projection "$PWD/profiles/common-build-tools/javascript-projection.py"
```

The host checks passed 21 package-controller tests and 22 focused Node tests.
The new isolated package build produced a 1,677-entry ASAR; its SHA-256 matches
the SBOM, which records all four common runtime module versions and contains no
old private archive hashes. The production-only registry audit covers the 28
archive-pinned runtime packages, not the separate upstream development
dependency graph. Package lifecycle, target startup, and kernel sandbox
acceptance remain unverified.
The application package requires the matching Electron runtime package.

## GN and C++ target inputs

The NetBSD target sets `use_audioio=true`. Media then plays through
audio(4) `/dev/audio` with the `media/audio/audioio` backend of the pinned
chromium-nb overlay, as `www/chromium` does with its default NetBSD
`sunaudio` option. Without it, no audio backend is built and media plays
without sound. `probes/electron/tests/electron-audio-backend.py` checks the
selected GN value.

The GN and parser patches retain the exact Chromium pin above. Their only full
application order is [source-series.json](../../pkgsrc/devel/electron44/files/source-series.json),
consumed by `prepare-build-sources.py` after Electron's upstream series. Use the
[source preparation contract](../../pkgsrc/devel/electron44/source-preparation.md#ordered-build-sources)
instead of applying individual patches to a prepared production tree. The
individual patch descriptions below explain isolated regression coverage;
they do not define a second preparation sequence.
The selected host GN package must be `gn>=2610nb1`. Its compiler side outputs
are implicit Ninja outputs, so Chromium's `{{output}}` selects the object or
language-specific PCH while Ninja still tracks sidecars.

Electron uses the common Ports Expat for both host and target; its required
version is at least 2.10.0nb1. The producer validates both roles and the source
view masks bundled Expat headers. Skia uses its 64-bit position API.


Set `dawn_host_go_path` to the absolute path of a supported host Go executable
that satisfies Dawn's `go.mod`. Both toolchains forward this value to the same
source generator. Without an explicit path, the wrapper retains the upstream
DEPS-selected CIPD package. BSD hosts need an explicit native Go path; the
inherited CIPD platform mapping does not establish native BSD Go execution.
The patch replaces the unresolved pkgsrc `@GOBIN@` token in direct GN builds.
It keeps module mode, disabled CGO, output paths, and generator exit status.
The carried [source tests](tests/dawn-host-go.md) distinguish host selection
from target compilation.

Set `use_system_libffi=true` for the common NetBSD target profile. Its libffi
package provides the shared `-lffi` contract and does not provide `libffi_pic.a`.
The pinned GN configuration selects `-lffi_pic` by default on NetBSD. The explicit
system setting selects target pkg-config metadata and `-lffi` instead. A bounded
fixture checks both NetBSD settings and the unchanged Linux default. This profile
selection does not establish the complete SwiftShader or Electron link.

The pkg-config patch keeps the effective `pkg/lib` value in the common cross
arguments. The legacy target block cannot append a later `lib` value.
Ordinary Linux, native, host wrapper and cached-result arguments stay unchanged.
The unbundle patch requires `READELF` for a NetBSD cross toolchain. It forwards
that value to the production shared-library wrapper. Native NetBSD, Linux and
host toolchains retain their existing `readelf` fallback. It does not enable
stripping or change the compiler selection. The assembler patch forwards
`ASFLAGS` and `BUILD_ASFLAGS` to their respective toolchains. Select the target
sysroot and other assembler flags through `ASFLAGS`. Unset values stay empty.
The Rust patch restores the pinned `bindgen`, `rustfmt`, and libclang paths
from `rust_bindgen_root`. It adds EmberBSD parser headers only to a NetBSD
target toolchain whose OS or CPU differs from the build host. Host actions,
native NetBSD, and unrelated target platforms do not receive those headers.
The x64 supplement extends the existing pkgsrc metadata selection and adds
`x86_64-unknown-netbsd` to the bindgen parser arguments. It preserves the
existing ARM64 selector and triple.
The resource-version patch preserves upstream Clang metadata for unchanged
upstream toolchains. The explicit native GCC16 family uses its accepted C/C++
drivers and GNU runtime. It does not use Clang's resource directory as a GCC
sysroot. The target C/C++ compiler remains GCC16.
The NASM patch restricts the `/usr/include/string.h` probe to Linux host builds. macOS provides this header through its selected SDK. Linux host detection and target GCC16 compilation stay unchanged.
The FFmpeg patch uses the configured cross prefix and requested target OS for x64 when `EMBER_FFMPEG_CROSS_PREFIX` is set. This prevents the host-arm64 path from passing Linux Clang `--target` flags to the NetBSD GCC toolchain. The default Linux build path stays unchanged.
The FFmpeg config-copy patch adds NetBSD to the generated configuration export list. It keeps the existing per-architecture and per-branding copy behavior.
The NetBSD backtrace patch uses the system `size_t` parameter and result.
The NetBSD path patch preserves a fatal invalid executable path without an
unreachable return. See [diagnostic validation](tests/netbsd-asan-compile.md).
The Base64 patch keeps invalid enum values fatal with the common `NOTREACHED()`
pattern. See [Base64 validation](tests/base64-invalid-policy.md). The ASan patch keeps intentional overflow and
underflow reads visible to runtime sanitizers while routing them through a
noinline address reader. This prevents GCC from rejecting the diagnostic test.
The GSL patch enables Clang-only lifetime annotations only on Clang. The Value
alias names its enclosing namespace explicitly for GCC. The FeatureState patch
keeps invalid values fatal and gives GCC an explicit constexpr return path.
The enum patch makes invalid enum values fatal after exhaustive switches.
The POSIX pragma patch selects Clang availability pragmas only on Clang.
The mkdir patch uses a boolean fallback for its boolean condition.
The Glib patch preserves controller lifetime checks during nested dispatch.
The placeholder patch constructs offsets in place and preserves stable ordering.
The WriteInto test patch preserves bounded copying and zero padding without
intentional `strncpy` truncation. It keeps all size and content assertions.
The network enum patch preserves fatal invalid-value paths in DNS, ipcz, and
WebRTC. The identifier patch uses one inline class-name entity across translation
units. It retains nested declarations, constexpr values, and PassKey access.
The Net/UI and HTTP follow-ups add fatal exits after exhaustive switches. They
retain parsing fallbacks, cookie policy, priority sentinels, and valid results.
The graphics enum patch preserves format, paint, shadow, and color-space
selection. Invalid terminal paths use the existing fatal mechanism.
The X509 patch removes a trailing dot with the shrink-only `pop_back()` operation.
Its hostname matching rules remain unchanged.
The Mojo validator patch uses an explicit boolean static-assert predicate.
It preserves compile-time rejection of null enum validators.
The Net/Mojo check patch enforces existing pointer prerequisites in release
builds. It keeps empty and non-associated-handle message paths valid. SPDY
checks stay inside their existing conditions; the cache loop reads pointers
by reference.
The Net devirtualization patch limits GCC16 PR122197 diagnostic scopes to two
derived destructors and one boolean load on proven impossible speculative paths.
Virtual ownership and production compiler flags stay unchanged. Real bounds
errors outside those locations remain fatal. Retire the scopes after a compiler
repair passes the two production inputs and their bounds controls.
The Net enum-exit follow-up preserves socket states, protocol names, dictionary
decoding, session policies, and closed-protobuf presence checks. Its 30 fatal
terminals apply only after the existing exhaustive switches.
The accessibility/display patch preserves XOR check grouping, reads attribute
entries by reference, and makes invalid accessibility enum exits fatal.
The D-Bus map patch builds its element signature with the constexpr array
length. It removes the array marker and final NUL without an implicit suffix
`strlen`. Map iteration, dictionary entries, and wire signatures stay unchanged.
The NetBSD keycode patch selects the existing evdev conversion API on NetBSD.
It keeps the native XKB table, offset, bounds, and media-key normalization.
Use the common `input-headers` package for the Linux input protocol constants.
For Mac→NetBSD Electron/ANGLE, also stage Mesa 26.2.5 public GL API headers
(`gl.h`, `glx.h`, `glxext.h`, `glext.h`, plus `KHR/khrplatform.h`) from
`pkgsrc/graphics/MesaLib`'s distfile into the clang-final sysroot at
`usr/pkg/include/GL/` (and `usr/pkg/include/KHR/`). Keep the existing X11
protocol headers (`glxint.h`, `glxmd.h`, `glxproto.h`, `glxtokens.h`). ANGLE
`SystemInfo_x11.cpp` stubs `CollectMesaCardInfo` on NetBSD so a host XQuartz
`__has_include(<GL/glx.h>)` cannot force a sysroot-missing include.
FFmpeg NetBSD configs are copied from Linux at configure/build time; `ensure_ffmpeg_netbsd_config` then clears `HAVE_GETAUXVAL` because NetBSD has neither `getauxval(3)` nor `<sys/auxv.h>` (x86 CPU flags still use CPUID).
Gemmlowp's `GlobalMutexes` function-local static `Mutex` needs `-Wno-exit-time-destructors` (or a clang diagnostic ignore) because `tflite_kernels` stays on `chromium_code`.
The [runtime fixture](tests/keycode-runtime.cc) checks the actual converter.
The Wayland patch adds fatal exits after exhaustive internal enum switches.
It keeps valid protocol mappings and unknown-wire rejection. It also declares
the complete display-delegate type and the shared header's public dependency.
See the [Wayland checks](tests/wayland-gcc16.md) for the scope and limits.
The TFLite arithmetic patch makes existing comparison grouping and product
conversions explicit. It preserves arithmetic operations and supported types.
See the [TFLite checks](tests/tflite-gcc16.md) for the verification scope.

Check the prepared LiteRT sources before you link the V8 snapshot generator.
Pass the same LiteRT directory as for `--ml-litert-source`. The Chromium checkout
has a different model source list. The core needs both the subgraph call graph
and its reference visitor. Only the XNNPACK build needs the QSA delegate.

```sh
"$PYTHON" -B probes/electron/tests/litert-runtime-sources.py \
    --source "$WORKSPACE/src" --litert-source "$LITERT_SOURCE"
```

The GBM patch uses an ELF weak reference for the optional per-plane fd function.
It keeps the function-presence check and existing DRM fallback. Its buffer-usage
switch gains a fatal terminal. See the [GBM checks](tests/gbm-gcc16.md).
The network policy/traits patch makes exhaustive enum exits explicit and
rejects unknown device-session union tags without changing the output. Closed
DNS enum validation remains before native conversion. See the
[network policy checks](tests/network-policy-traits-gcc16.md).
The event/Lottie patch makes internal enum exits fatal and inserts a copied
local handler value through emplace. It preserves handler priorities and
animation progress. See the [event checks](tests/ui-event-lottie-gcc16.md).
The ANGLE AST patch gives checked allocation its explicit size type, inserts
a local pointer through emplace, and checks unary diagnostic descriptors. A
GCC16-only scope covers the proven saved-stack false positive. See the
[ANGLE AST checks](tests/angle-ast-gcc16.md).
The Blink declaration patch uses injected constructor names and qualifies the
vector construction-traits alias. It preserves the constructor bodies and
allocator behavior. See the [Blink declaration checks](tests/blink-string-vector-declarations-gcc16.md).
The Blink container annotation sentinel has a WTF-specific name, so Abseil's
function-like ANNOTATE_CONTIGUOUS_CONTAINER macro cannot enable Blink's
sentinel guards when container annotations are unavailable. This preserves
non-ASan Vector inline capacity and the ASan no-inline layout; sanitizer
annotation predicates and calls are unchanged. See the
[container sentinel regression](tests/README.md#blink-container-annotation-sentinel).
The SVDF patch passes null for unused integer GEMM scratch in its existing
null-context call. It preserves the floating result buffer and restrict
contract. The [TFLite checks](tests/tflite-gcc16.md) include real numerical
and UBSan execution on NetBSD AMD64.
The IME/network follow-up adds explicit terminals to eight exhaustive-switch
consumers. It preserves closed TextInputMode validation and the existing
32-bit allocation branch. See the [end-path checks](tests/ime-network-endpaths-gcc16.md).
The scenario patch keeps the shared-memory padding diagnostic fatal on
both Clang and GCC. The QUICHE patch checks allocation and handshake invariants,
compares the selected subprotocol without signed conversion errors, and obtains
Settings frames through the existing typed visitor. The Dawn template selects
Clang-only CFI exclusions only on Clang. Generic sanitizer annotations remain
available to other supported compilers.
The Dawn type and dispatch patches preserve Result alignment checks and the
full-width flag conversions. See the [GCC16 checks](tests/dawn-gcc16.md) for
production regressions, negative controls and analysis limits.
The PFFFT patch limits assert-only SIMD validation to assertion-enabled builds.
It retains the public validation symbol and every debug assertion.
The Opus patch retains stack allocation and selects its existing `stdlib.h`
fallback on BSD systems. Other platforms retain their header selection.
The WebRTC media follow-up adds fatal exits after exhaustive codec, transport,
audio, sampling, and task-priority switches. It keeps Clang deprecation pragmas
Clang-only. Both public headers export the checks library through GN.
The parser patch removes three GCC-only diagnostic switches and `--param=`
optimizer settings only from libclang's inputs. Target compiler arguments,
`-Werror`, target triple, and sysroot remain unchanged.
The locale patch restores exclusive font conditions for Mac host resource builds.
It keeps the existing Linux/BSD font selection. See the
[production GRIT gather checks](tests/grit-locale-platforms.md).
The host-Node input patch selects executables by `host_os` for generic Node
and TypeScript protoc actions. It retains Linux Node for remote workers.
The qualified-host patch adds an explicit local `EMBERBSD_HOST_NODE` path.
Obtain it from the accepted SDK `node` role. Keep the same controlled environment
for GN generation and every dependent action. An explicit path must name an
absolute executable file. An empty, relative, missing or nonexecutable selection
fails. No PATH lookup or bundled fallback follows an explicit failure.
The selected local route refuses remote execution and declares only the selected
Node executable in both generic and TypeScript runtime inputs.

The patch restores the production exact version check removed by pkgsrc's
`www/chromium/patches/patch-third__party_node_check__version.py` (revision1.23).
Source preparation takes the exact host version from `pkgsrc/lang/nodejs/Makefile`.
The source receipt covers the expanded patch. Prepare the sources again after a Node.js update.
The unchanged JavaScript equality check runs before its success marker is written.
The unset selector keeps the upstream executable and Node24.12.0 version input.
This path check does not qualify a provider. Native SDK and JavaScript action
acceptance remain required. Run the source controls with the selected native Node and current common recipe:

```sh
"$HOST_PREFIX/bin/python3.15" probes/electron/tests/qualified-host-node.py \
  --source /absolute/patched/Chromium --pkgsrc /absolute/current/pkgsrc \
  --node "$HOST_PREFIX/bin/node" -v
```

The existing host-input integration test still checks the unset upstream route.
Actual GN input graphs and JavaScript/TypeScript actions for an explicit qualified
provider must also pass before an Electron build.
The Electron main patch checks NetBSD before the Linux platform alias.
It selects the upstream POSIX main and stdio helper for NetBSD. Its glibc
environment shim stays in the unchanged Linux branch.
The BSD helper patch follows the existing `compile_suid_client` boundary.
It omits the Linux namespace/SUID executable and its distribution-only strip
target on BSD. The root aggregate also omits that unsupported helper.
Its other network and sandbox test dependencies remain. Generic ELF stripping
and the existing NetBSD policy remain.
No runtime sandbox flag changes. The current NetBSD policy does not establish
file, process, or network isolation; that OS acceptance gate remains open.
The distribution patch uses the explicit target OS argument for archive
selection. BSD archives prefer stripped ELF companions under canonical names.
Native Linux, macOS bundle, and Windows archive behavior remain unchanged.
The Mac patch keeps ordinary DWARF in host objects during cross-builds. Target
GCC16 still emits split DWARF. Native Mac toolchain arguments stay unchanged.
The PartitionAlloc patch matches NetBSD's const-qualified `malloc_usable_size`
declaration. It also uses a width-checked unsigned shift for the existing slot
metadata invariant. It keeps other libc signatures and allocator policy.

The reader, wire and media follow-ups preserve closed-enum validation and
array-query sizes. The [GCC16 checks](tests/gcc16-reader-wire-media.md) describe
production compiler results, target fixtures and analyzer limits.

The context, vector and enum follow-ups preserve null initialization, saved
block fields, URL adjustment order and unknown Perfetto wire values. The
[focused checks](tests/gcc16-context-vector-enums.md) describe production
GCC16 comparisons, staged shared-image checks, the 18-case target enum
fixture and analyzer limits. WebRTC checks retain NAL validation and copy
behavior. Complete Electron and Blanc acceptance remain pending.

The [optional link launcher](tests/linker-launcher.md) coordinates native links
across participating builds. It covers target and Mac host C/C++ and final
Rust links. Empty settings preserve existing commands. The reusable rule
checker verifies captured production commands before the production build starts.

## Native and target compiler selection

The unbundled target uses Chromium's existing `is_clang` argument. Set it to
`true` for the ordinary Clang SDK, or `false` for an explicit GCC platform.
The `:host` unbundle toolchain separately defaults `unbundle_host_is_clang`
to `true`. Set it to `false` only when selecting a native GCC prefix.
The [family patch](patches/gn-unbundle-compiler-family.patch) prevents a GCC
target from silently switching native tools into GCC mode. It does not detect
the compiler family from an executable name or replace missing tools.

Supply target commands through `CC`, `CXX`, `AR`, `NM`, `READELF` and their
flag variables. The unbundled host uses the independent `BUILD_*` commands
and flags. Select these commands through the SDK before generating GN files.
For a macOS host, retain the existing Apple Clang toolchain labels and select
`clang_base_path` from the native prefix. The explicit macOS GCC families below
are alternatives. Neither path may substitute Xcode or ambient build tools.
The Mac ABI SDK, deployment flags and required Apple tools remain explicit
native inputs. Target libraries must come from the EmberBSD sysroot.

Run the [family selection check](tests/gn-unbundle-compiler-family.py) with
`--source` and an explicit `--gn`. Six GN cases exercise both target modes,
the independent host default and both explicit host modes. With
`--baseline-source`, two negative cases demonstrate the inherited-mode defect.
Compiler paths, linker drivers, CPU/OS and assembler flags must stay separate.
After the carried link-launcher patch, add `--check-linker-launcher` for four
more GN cases: empty and selected target launchers under both compiler families.
The independent host toolchain must not inherit the target launcher.
These small GN fixtures run no compiler, Ninja or complete Chromium graph.
The ordinary Electron recipe still needs the full dependency sync, BSD overlay
integration and GN bindings; its initial DEPS input preparation is available.

## Native Wayland scanner selection

The [scanner patch](patches/gn-wayland-scanner.patch) adds the GN argument
`wayland_scanner_executable`. Select the native Ports prefix through the SDK
and set this argument to its absolute `bin/wayland-scanner` path. The common
[Wayland provider](../../profiles/common-graphics/cross/wayland.md) and its
[cross selector](../../pkgsrc/devel/wayland/cross-scanner.mk) own native tool
validation. GN checks the absolute-path contract and keeps the executable as
an action input, so replacing it triggers protocol regeneration. This selects
only the host generator; target Wayland libraries retain their own selection.

When the argument is nonempty, protocol actions omit the bundled scanner
build dependency and execute the supplied tool. Missing or nonexecutable tools
fail without fallback. The default empty argument preserves Chromium's host
scanner target and command. Existing generator types and wrapper behavior stay
unchanged.

The [GN/Ninja regression](tests/gn-wayland-scanner.py) reads the three exact
pinned Wayland files from an acquired Chromium Git checkout and verifies that
the prepared leaf still matches them. It applies the public patch in a separate
fixture, runs all four generation modes with the real native scanner and checks
executable-input rebuilds, default dependency routing and refusal cases. Its
default producer copies the native binary to the expected bundled output path;
it does not compile the bundled scanner. No production sources or installed
tools are modified. This checks protocol generation, not the full Chromium
graph, C/C++ compilation, target ABI or Electron runtime.

## Explicit Darwin SDK metadata

The [Darwin metadata patch](patches/gn-darwin-sdk-metadata.patch) keeps
`//build/toolchain/mac:clang_arm64` available for native host generators while
an independent target toolchain builds EmberBSD. Select `emberbsd_sdk_source`,
`emberbsd_xcode_version_plist`, `emberbsd_mac_toolchain_bin` and `mac_sdk_path`
together. The first input must provide the common SDK Python API 1 and
[`DARWIN_SDK_API = 1`](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/src/emberbsd_sdk/darwin_sdk.py).
The native bin directory comes from the recipe's selected host prefix; the
macOS SDK supplies ABI headers/libraries and metadata, not compiler tools.

The adapter reads the three explicit plists through the shared SDK reader,
compares the required SDK minimum numerically and formats Chromium's DTXcode
fields. It never runs `xcrun`, `xcodebuild`, `xcode-select` or `sw_vers`. Missing
or partial explicit selections fail. With all three EmberBSD arguments empty,
the original upstream discovery behavior remains. The three plist paths are
GN inputs, so metadata changes trigger Ninja's GN regeneration.

The [actual GN/Ninja test](tests/gn-darwin-sdk-metadata.py) applies the patch to
the exact pinned `mac_sdk.gni`, checks actual SDK values, empty-PATH and
process-audit controls, incompatible SDK API, partial arguments, numeric version
ordering and plist regeneration. Imports unrelated to this metadata leaf are
small fixtures; the test does not compile host or target code, generate the
complete Electron graph or establish runtime compatibility. The ordinary
recipe controller must supply these inputs when it selects its native toolchain.

## Explicit native macOS GCC host alternative

The [native GCC16 patch](patches/gn-mac-gcc16-host.patch) follows the link-launcher
patch in the source series. It is pinned to Chromium source
`88173c9141d8c62936a1796b58d3fe3b9e60a1ab`. The source checks accept the exact
three files before or after this patch. They do not execute GN or a compiler.

Run `tests/gn-mac-gcc16-scope.py --source /absolute/chromium/src
--gn /absolute/native/gn` for the compiler-selection regression. It evaluates
both production templates with a real GN binary. The 14 cases preserve explicit
false, explicit true, and the default true under both inherited compiler modes.
A missing `toolchain_args` scope must fail. The private local scope also supplies
`forward_variables_from`; it does not become a toolchain argument. The fixture
defines no compiler rules and does not run Ninja. Add `--baseline-source` with
the pre-repair tree to confirm both original parser failures. This adds two
negative cases. It does not validate the full Chromium graph.

The Mac runtime configuration retains Clang's `-mmacos-version-min` spelling.
The GCC route uses `-mmacosx-version-min` in the same argument position.
Both routes use the selected `mac_deployment_target` value.

Supply `mac_gcc_cc` and `mac_gcc_cxx` from the raw executable paths in the
accepted native SDK command tuples. Supply each ordered tuple tail through
`mac_gcc_cc_args` and `mac_gcc_cxx_args`. Set `mac_gcc_llvm_bin_path` from the
same accepted auxiliary-tool records. A directory name does not qualify its
contents. Do not put shell command strings in the executable arguments.
The patch rejects one-sided bindings and arguments without executable paths.
For a macOS ARM64 host and a NetBSD x64 target, select both families:

```gn
host_toolchain = "//build/toolchain/mac:gcc_arm64"
v8_snapshot_toolchain = "//build/toolchain/mac:gcc_arm64_v8_x64"
use_v8_context_snapshot = false
```

Both compilers emit native ARM64 Mach-O objects. The snapshot family sets
`v8_current_cpu="x64"` for V8 code generation. It does not require an x64
Darwin compiler. Keep the independent NetBSD target toolchain, target sysroot,
ABI flags and target custom libc++ selection. The two new native families
set both custom libc++ flags to false and use the accepted G++ runtime defaults.
Keep the Mac SDK root and deployment value consistent with the native ABI
selection. Do not pass the NetBSD sysroot to the native family.

Both native families select the platform allocator. They set
`use_partition_alloc=false`, `use_allocator_shim=false`, and
`use_partition_alloc_as_malloc=false` in their toolchain arguments. The derived
Rust-host and system-allocator families inherit these settings. The independent
NetBSD target retains its allocator and security settings. V8's snapshot CPU,
startup-data generation, and snapshot layout flags stay unchanged.

This removes the host PartitionAlloc and Apple allocator-shim dependency. It
does not port other Mac Objective-C++ sources in Chromium base or crypto. Those
host generator dependencies still need source and build validation. Do not treat
these source checks as an Objective-C, ARC, or complete Electron acceptance run.

This Mac-to-NetBSD GCC configuration uses V8's ordinary external startup blob.
Keep `v8_use_external_startup_data=true`. `use_v8_context_snapshot=false` selects
the existing non-Blink-context path. It keeps V8's snapshot generation and x64
snapshot layout. The existing cross-OS Node startup and code-cache settings,
V8 sandbox settings, integrity fuse, and runtime checks stay unchanged.

Apply the [checksum-input patch](patches/electron-snapshot-checksum-input.patch)
from the Electron source root before this configuration. It generates the same
checksum header from `snapshot_blob.bin` when the context optimization is off.
The context-enabled input stays unchanged. This change does not add an
internal-startup-data Electron configuration. Use a fresh output directory; an
old checksum header is not an input for the new configuration.

```sh
cd /absolute/chromium/src/electron
# electron-snapshot-checksum-input.patch is included by source-series.json.
```

The [source checker](tests/electron-snapshot-checksum-input.py) verifies both
input/dependency pairs and the retained external-data/default-toolchain guards. Run it with the
selected Python and `--source /absolute/chromium/src/electron`. The probe recipe
still lacks a complete GN build interface. These instructions do not establish
generation, packaging, loading, or host-generator acceptance.

The common [V8 source owner](../../scripts/source-inputs/v8/README.md) owns
`v8_host_paxctl` and the wrapper. The
[Chromium snapshot patch](patches/chromium-snapshot-host-paxctl.patch) uses
the same selected host tool and snapshot-toolchain-qualified executable.
The Electron controller requires the `paxctl` role from the selected native
prefix on NetBSD hosts and passes its qualified path to GN; macOS and Linux
hosts do not invoke this NetBSD utility. The wrapper rejects non-absolute
paths and propagates failures without leaving a success stamp.

The [GN matrix](tests/snapshot-host-paxctl-gn.py),
[controller selection test](tests/snapshot-host-paxctl-controller.py), and
[common V8 wrapper test](../../pkgsrc/lang/v8/tests/host-paxctl.py) cover
the selection and failure contracts. Actual NetBSD-host permission execution
remains unverified. This does not change target browser PaX or sandbox policy.

The [Apple C++ split](patches/base-apple-cxx-platform.patch) moves existing
CoreFoundation string conversions, Mach/CoreFoundation time code, and the complete
`BaseBundleID` getter, setter, and shared override state into three C++ files.
It also moves the complete C++ `SysInfo` Apple implementation to a `.cc` file
and the exact Mach `YieldCurrentThread` and pthread `SetName` implementations
to separate C++ files. Thread name registration stays in the common implementation.
Public headers, lifted function bodies, branding defaults, platform branches,
and runtime behavior stay unchanged. NSString and NSDate bridges remain in the
mixed sources. The existing Apple GN branch registers the C++ sources and retains
the four remaining Objective-C++ files.

The [source checks](tests/base-apple-cxx-platform.py) accept the complete pinned
Chromium source before or after this patch. Run them with the selected Python
and `--source /absolute/chromium/src`. They use no GN, compiler, or native tool.
This split does not provide a complete host-only base target. Other required
Objective-C++ dependencies remain. GCC16 compile/link checks, static analysis,
and the applicable upstream runtime tests remain required. These source checks
do not establish host-generator, ARC, or Electron acceptance.

The Apple link driver receives one C++ executable and its separate ordered
arguments. Rust proc macros receive the same executable and ordered link
arguments. The existing link launcher, environment order and final-link pool
stay in place. Clang PCM modules and the Clang coverage wrapper are unsupported
under the explicit GCC family and must not be replaced by stubs.

After source checks, run finite GN generation cases for default and empty
bindings, both GCC families, missing bindings, and derived Rust and allocator
families. Then inspect the complete production graph and every selected
compiler, action and native-link route. Verify native C/C++ runtime behavior,
required generators and the x64 snapshot with the accepted SDK. Objective-C
and ARC capability must follow the actual selected graph. These source-only
checks do not qualify those capabilities or a complete Electron build.

GN and allocator checks are in the [GN regression guide](tests/README.md).
Focused C++ checks are documented in the [libc++](tests/libcxx-gcc16.md) and
[Perfetto](tests/perfetto-gcc16.md) regression guides. See the
[Chromium GCC16 checks](tests/chromium-gcc16.md) for base and allocator coverage.

Apply the carried libc++ fix from its separate source root after its exact
DEPS revision and Electron patches are present:

```sh
cd /absolute/chromium/src/third_party/libc++/src
# libcxx-gcc16-maxsize-function-sbo.patch is included by source-series.json.
# libcxx-gcc16-recursive-function.patch is included by source-series.json.
# libcxx-gcc16-recursive-clone.patch is included by source-series.json.
# libcxx-gcc16-pair-lazy-assign.patch is included by source-series.json.
# libcxx-gcc16-allocation-object-limit.patch is included by source-series.json.
```

The fix bounds string allocation arithmetic and preserves the allocator-free
short buffer. The legacy function implementation uses one size, alignment,
and copy predicate for inline construction, cloning, and destruction. Its
storage layout and virtual interface stay unchanged. GCC diagnostics remain
enabled. The recursive-function patch removes the GCC fallback `always_inline`
from `std::function::operator()`. The clone patch preserves hidden visibility
without forcing recursive `__clone()` inlining. Focused regressions do not
establish a complete runtime build.

The pair patch evaluates assignment constraints lazily. It avoids an unnecessary
trait check on an incomplete second element when the first is not assignable.
The allocation patch rejects byte counts above the implementation object-size
limit before multiplication and allocation.

Apply the Abseil and ipcz follow-ups from their separate DEPS source roots:

```sh
cd /absolute/chromium/src/third_party/abseil-cpp
# abseil-btree-node-kind-gcc16.patch is included by source-series.json.
cd /absolute/chromium/src/third_party/ipcz
# ipcz-checked-cast-gcc16.patch is included by source-series.json.
# ipcz-typed-release-gcc16.patch is included by source-series.json.
```

The B-tree split uses the leaf/internal choice already made by its caller.
Leaf splits do not instantiate child-pointer operations. The ipcz cast checks
both integer bounds with the existing hardening policy. Typed reference release
retains the concrete API object hierarchy and virtual destruction. Node layout,
reference-count storage, ordering, and the public handle ABI stay unchanged.
The carried upstream tests cover B-tree splitting, integer boundaries, and
mixed typed/untyped reference ownership. Test compilation does not establish
runtime execution.

Apply the ANGLE follow-up with `-p1` from the separate `third_party/angle`
DEPS source root:

```sh
cd /absolute/chromium/src/third_party/angle
# angle-scratch-move-gcc16.patch is included by source-series.json.
# angle-netbsd-pci-backend-selection.patch is included by source-series.json.
```

The ScratchBuffer move constructor initializes its empty destination before
swap-based assignment. Its carried tests cover data ownership, countdown
preservation, moved-from reuse, and an empty buffer with an eternal lifetime.
The PCI selection patch excludes the unused Linux libpci backend on NetBSD.
NetBSD retains its existing Mesa/GLX GPU information path and graphics backends.
See the [Chromium GCC16 checks](tests/chromium-gcc16.md) for validation limits.

The pinned Perfetto checkout has a separate GCC16 warning patch. Apply it from
the Chromium source root after the NetBSD adaptations:

```sh
cd /absolute/chromium/src/third_party/perfetto
# perfetto-gcc16-warning-cleanups.patch is included by source-series.json.
```

The bounded MurmurHash tail loop preserves little-endian hash semantics and
avoids out-of-range switch reads. Console formatting now caps the track title
at its 15-byte buffer limit and passes a non-null pointer for an absent
annotation name. Focused GCC16 production-translation-unit checks and golden
vectors cover these changes; they do not establish a complete runtime build.

The V8 patch keeps `TaggedPayload` trivially copyable and permits GCC's generic
atomic-load result storage, marks the Linux-oriented address-space label as
unused on targets without naming support, and makes the Karatsuba threshold
comparison unsigned. It also qualifies the `HeapGrowingMode` enum alias and
uses Clang's `nodebug` attribute only when the compiler supports it. Its
regression replays four production GCC16 compile commands before and after the
patch. It does not disable warnings or change the pointer-table layout.

Apply the V8-specific patch from the pinned V8 source root after the Chromium
NetBSD adaptations:

```sh
cd /absolute/chromium/src/v8
# v8-gcc16-netbsd.patch is included by source-series.json.
```

Use the [V8 GCC16 regression guide](tests/v8-gcc16-netbsd.md) to replay the
production target commands.

## Build parallelism

`--jobs` (the recipe's `EMBERBSD_ELECTRON_JOBS`, defaulting to `MAKE_JOBS`)
controls Ninja's concurrent actions. The controller sets `PYTHON_CPU_COUNT=1`
only in Ninja's execution environment: the selected Ports Python exposes one
CPU to the nested Mojo and Blink multiprocessing pools. Each generator thus
runs its Python work serially instead of multiplying the Ninja job budget by
the host CPU count. Source verification and saved configuration are unchanged;
changing the job count does not require clearing compatible objects.

[The generator regression](tests/electron-generator-jobs.py) uses real selected
Ninja and Python to check both CPU discovery APIs and nested worker counts.
This is a parallelism policy, not an aggregate memory limit for the build.

## Acceptance

For the inherited-descriptor regression, run the installed Electron as an
unprivileged user in a working target graphical session with a private HOME,
XDG directories and session D-Bus. Select the target Python, installed Electron,
expected version, and a new output directory explicitly:

```sh
/absolute/dbus-run-session -- /absolute/python3 -B \
  probes/electron/tests/electron-closefrom-runtime.py \
  --electron /absolute/electron --expected-electron VERSION \
  --output /absolute/new-result-directory --timeout 30
```

The test passes descriptors 171 and 300 to Electron, starts a sandboxed
renderer, and requires socket EOF while both processes remain alive, followed
by a renderer proof and normal shutdown. It records logs and `result.json` in
the new output directory and cleans up its owned process group on failure.
This test covers descriptor closure; it is not full browser or sandbox acceptance.

Run the installed package in the selected EmberBSD target. Check HTTPS navigation, tabs,
Russian text input, file download, ad blocking, persistent profiles, private
profile cleanup, site permissions, sandbox behavior, and package lifecycle.
Check touch input, media codecs, and hardware acceleration separately. Record
target identity, kernel revision, package hashes, and test results.

Blanc is MIT licensed. Its filter lists are CC BY-SA 3.0+, and its name and
logos are trademarks. Resolve redistribution terms before publishing Blanc or
its filter lists.

Owner: Ports (recipe) and OS (kernel/libc gaps).
Task: E12 in the private debt registry.

## Tiling and accessibility positions with GCC 16

[The tiling and AX patch](patches/cc-ax-position-gcc16.patch) preserves the
public tile alias and existing position cases. Its [verification scope](tests/cc-ax-position-gcc16.md)
records five passing production consumers, unchanged analyzer findings and
explicit Cppcheck parsing limits. The upstream AX unit object remains blocked
by four inherited parameterized GTest linkage errors; target execution is pending.

### Refresh a configured Node provider

The common Node provider selects Electron's `electron_js2c` action through
`node_embedder_builtins_target` and `node_embedder_builtins_output`. Node's GN
target then compiles `electron_natives.cc` into `libnode` and enables its builtin
registration. Generating that file without selecting the hook leaves Electron's
bootstrap modules unavailable at runtime. A configured graph from before this
selection needs a normal `reconfigure`; Ninja rebuilds the affected Node objects
without clearing the Chromium outputs.

`pkgsrc/devel/electron44/files/build-electron.py reconfigure` accepts the same inputs as
`configure` and regenerates the existing `--work` graph. It allows GN feature and compiler option changes while checking target and
toolchain identity. Compiler bindings are immutable and their content-addressed
paths change when their commands change, so Ninja rebuilds affected commands.
On Darwin, reconfigure also accepts a coherent deployment minimum change when
the selected host and target bindings, SDK and runtime remain unchanged. GN
updates the derived host flags and Ninja rebuilds affected host and dependent
actions through their changed commands.
The prepared Node actions record the selected Node, TypeScript and Rollup paths
and versions in their command lines and use those selections. After a provider
update, reconfigure records the current versions; changing a path or version
makes Ninja rerun the affected actions. Each action rejects a version that has
changed since configuration. A verified common Node source refresh may update
its prepared-source receipt and source identity; the Node ABI number and the
selected helper/header identities remain fixed. Existing objects remain for
Ninja to update. A failed or interrupted GN generation leaves
`reconfigure-incomplete` and prevents `build`; rerun
`reconfigure` successfully before building. After preparing a changed Ports
source patch series, add `--refresh-source-view` to recompose the generated
source view from those verified inputs. With the workspace and output locks held,
it verifies the view and updates changed leaves, preserving the rest; structural
changes use a verified replacement. It refuses nested outputs in `source-view/src/out`.
An interrupted leaf update blocks verification until refresh resumes from the
verified inputs; a missing view can also be recovered. The sibling `work/out`
and its Ninja objects remain intact, so Ninja rebuilds changed inputs and their
dependents. Use the normal `reconfigure` without this option for graph-only
changes. This operation does not establish
that changed compiler or sysroot contents at the same paths are compatible.
Use a new output when those inputs have changed incompatibly.

The selected system Abseil unbundle shim exports `flags:marshalling` for
consumers of Chromium's `absl_full_deps`, using the installed
`absl_flags_marshalling` pkg-config entry. The focused regression
`tests/abseil-flags-marshalling.py` accepts a prepared pre-patch Chromium
`--source`, selected `--patch-tool` and target `--sysroot`; it applies the
actual patch with zero fuzz and checks the dependency and installed inputs.

On NetBSD, the PartitionAlloc mmap adapter requests maximum future read,
write and execute permissions so the generic page allocator can perform its
supported later permission changes. These maximum permissions do not grant
access immediately; PaX still rejects an active writable-executable mapping.
This generic contract does not provide a per-heap non-executable guarantee.
The selected serial test target also includes focused PartitionAlloc page
permission and decommit regressions. To check PaX's active-RWX rejection, run
without a debugger after confirming PaX is active and set
`EMBERBSD_TEST_PAX_MPROTECT=1`; without that explicit input the PaX-specific
test reports SKIP. The kernel's ordinary PaX policy remains in effect. Target
Clang Static Analyzer on the affected page allocator translation unit fixed a
new dead store and retains an existing `spinning_mutex.h` dead-store finding,
also reproduced on the unmodified baseline; this is not a zero-warning result.

The NetBSD serial regression can be selected explicitly in an existing output
without replacing its Electron packaging root. Run `reconfigure` with
`--test-target //services/device/serial:netbsd_serial_refresh_unittests` and
the same producer inputs, then use `build-test` with the same inputs, an
absolute new `--diagnostic-output` outside all selected inputs, a prepared
`--test-fonts-source`, and a chosen `--jobs` budget. Add `--test-dry-run` to
measure this target without compiling. This builds the focused test only and
writes its log there. Run the resulting executable with its generated
`test_fonts` and `etc/fontconfig` data on a compatible NetBSD target.

Prepare the selected font input with the owner's `test-fonts-source.py`,
passing absolute `--workspace`, `--ports-source`, `--sdk-source`, `--archive`,
`--destination`, `--git` and `--lock-root` paths. Supply the object named by
the selected Chromium DEPS entry from its `chromium-fonts` GCS bucket; the
owner checks the exact object, generation, size and SHA-256 before using the
SDK archive and prepared-tree receipt. The package identifier in that receipt
identifies a selected fixture, not an installed runtime package. The Chromium
`third_party/test_fonts/LICENSE` supplies the font attribution. The test
controller uses a guarded temporary link and removes it before final source
validation; after interruption, repeat with the same selected font source to
recover its own link. Foreign links are rejected.

 To remove the
extra root on a later reconfigure, pass `--clear-test-target`. A reconfigure
without either flag retains the saved selection. Keep diagnostic output
separate from package and release storage; the controller guards its known
input paths, not arbitrary external release locations. This test does not
instrument memory or replace the native GUI and hardware checks.

For a package workflow, invoke every controller phase (configure, reconfigure,
build and runtime installation) from the same current exported `FILESDIR`: for
example, `$PKGSRCDIR/devel/electron44/files/build-electron.py`. Host buildlink
identity records the owner file paths. A standalone canonical checkout is also
supported when every phase uses that checkout.

To move an existing producer to a different verified source workspace, run a
separate `reconfigure` with `--previous-source` naming the workspace recorded
in the saved configuration and `--refresh-source-view`. The controller checks
the saved and selected source identities, provider payloads and build inputs;
it does not build from the previous workspace. Under the work and source locks,
the old view is checked read-only for ownership before retirement: every
present entry must match the verified old source and provider callbacks remain
strict. Source entries absent from the old view do not need to be created.
This check does not establish that the old view is complete or suitable for a
build. Ordinary build, new-view verification and candidate verification retain
their full checks.

The source-origin transition verifies the replacement before committing the new
configuration. Its backup and saved configuration are temporary transaction
state used for guarded recovery after interruption; old and backup verification
never refresh or activate components. The sibling `work/out` and compatible
Ninja objects remain in place. When creating an initial replacement view,
unchanged first-party Chromium mirror files reuse the verified old view only
after a full content and mode comparison. Git metadata, created files, Electron,
V8 and third-party provider projections use their normal source paths. Provider,
receipt and host buildlink checks
remain in force, including checks of non-makefile inputs.
Before composing the view, the controller prepares generated source inputs:
GN metadata, nonshared FFmpeg configuration and the selected Darwin dsymutil
binding. Rust standard libraries are required only for a build. Leaf refresh
adds a tool link only for an explicitly selected binding. On recovery, it
refreshes only an existing new view through the normal verified leaf transaction;
the retired view and committed cleanup remain read-only.

Internal ML aliases use relative paths, so a verified view survives the origin
transaction's renames. To normalize legacy absolute aliases during this
reconfigure, explicitly pass `--migrate-ml-alias-root`: before the transaction
this must be the existing stable view; for an interrupted post-swap transaction
it must be the previously observed factory view root. The controller verifies
the selected views and exact old targets before replacing aliases under the
work lock. Recovery accepts only the expected old or relative target; ordinary
verification accepts only the relative form. Initial normalization precedes
the source-origin transaction and preserves the existing configuration and out.
Once both aliases have been normalized, retry an interrupted origin transition
without `--migrate-ml-alias-root`; ordinary recovery prepares current GN metadata
and refreshes the verified new view.

Reconfigure accepts one scoped runtime-view update: pass a different protoc
runtime-view directory that preserves every existing alias and canonical target
and only adds aliases for libraries selected by the native buildlink and staged
under the selected host runtime. Its recorded runtime inputs may gain only those
new targets. Keep the previous view intact while reconfiguring. Node and Perfetto
runtime selections follow the same new view; their launchers remain unchanged.
Other provider, compiler, runtime and ABI changes retain the existing strict
identity checks.

The Electron producer keeps its build `PATH` inside the selected native prefix.
Source metadata commands receive the explicitly selected `--git` as
`EMBERBSD_CONTROL_GIT`, without adding that control tool's directory to `PATH`.
The reconfigure command accepts the corresponding migration from the earlier
prefix-plus-Git-directory environment and rejects unrelated changes.

The producer expects the selected target Rust standard library to have already
been installed by the shared Ports package. It does not download or install a
private copy. On Darwin it binds Chromium's dsymutil path to the selected native
prefix and rejects an existing different tool. The presence check for Rust
libraries does not establish their provenance or target runtime compatibility.

Electron selects the common target `libdrm` with `use_system_libdrm`. Direct
Chromium references to `//third_party/libdrm` forward to the same target
pkg-config provider. The shared Ports recipe owns the implementation and NetBSD
PCI support; target link and GPU runtime acceptance remain separate checks.

Chromium 156 removed the legacy pointer-based AudioBus conversions; its span
implementation checks sizes before conversion. The current NetBSD Chromium
overlay also keeps mobile cross-device sign-in declarations under their matching
Android/iOS guards. The former AudioBus and sign-in guard patches are superseded.

### Native host buildlink view

`pkgsrc/devel/electron44/host-dependencies.mk` is the host dependency declaration shared by
Electron's pkgsrc consumer and its GN integration. `pkgsrc/devel/electron44/files/host-buildlink.py`
creates a separate native pkgsrc consumer using the selected SDK, package source
export, native binding and replacement stage. It runs pkgsrc's normal `wrapper`
phase with dependency installation disabled and prints the resulting `.buildlink`
path. All paths passed to the script are absolute; run it with the selected host
Python. Its `--help` lists the required paths. Use a new `--work` directory for
an updated selection, retaining prior outputs while they are in use.

When you move to a new export, retain the previous export and host profile
until `reconfigure` succeeds. The base profile can move with the export.
Its single literal include must select the recorded `EMBERBSD-DEFAULTS-MK.CONF`.
The controller compares both profiles, the included defaults and the generated
makefiles. A change to flags, providers or unrecorded paths stops reuse.

For native GN pkg-config queries using this view, the selected pkgconf's
`--define-prefix` derives include and library paths from each `.pc` file's
location in the view. Target and upstream pkg-config selection remains separate.
The view selects the dependencies named by the declaration and their existing
pkgsrc buildlink dependencies; it does not establish target runtime acceptance.

The Electron controller accepts `--host-buildlink-pkgsrc`,
`--host-buildlink-stage-root`, `--host-buildlink-base-makeconf`, and
`--host-buildlink-bmake-mk` together with the native C++ runtime binding. It
creates the view in its work directory and checks actual bmake includes,
selected package metadata and view links before reuse. For an explicit native
stage that supplies dependencies while retaining the selected host-prefix
toolchain and its runtime, select `--host-buildlink-host-toolchain` (pkgsrc:
`EMBERBSD_ELECTRON_HOST_BUILDLINK_HOST_TOOLCHAIN=yes`). This mode requires a
stage and no external host runtime and uses the ordinary native pkgsrc policy;
without it the stage keeps the SDK replacement-runtime binding and Darwin
bootstrap checks. The [host binding regression](tests/electron-host-binding.py) exercises
the generated makeconf directly and checks all three cwrapper argv without
overriding compiler paths in the test. This is the explicit [SDK host-toolchain
stage contract](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/native-checks.md). Reconfigure creates a
new view when these inputs change; build refuses a stale selection. A change of
pkgsrc export root requires both live selections to match their records and the
same links, generated inputs, external providers and invocation; changed mk
inputs are accepted only when those generated outputs remain equivalent. For host
protocol generators, `--protoc-runtime-view` selects the SDK's scoped Darwin
launcher. The launcher and actual runtime files are declared as GN action
inputs, and only its child process receives the runtime search path. Protoc's
plugins (protozero, cppgen, ipc) inherit that path, so the view must hold
their closure too, including every stage Abseil library; a partial view lets
the loader mix stage and installed libraries.

GN links its host `protoc` to the selected SDK executable. This preserves
the path to libraries that the loader finds relative to the executable.
For a host with the standard platform runtime, check the generated tool
after Ninja builds it. Use the output directory of the selected host toolchain.

```sh
"$HOST_PREFIX/bin/python3.15" -B probes/electron/tests/electron-protoc-runtime.py \
  --sdk-protoc "$HOST_PREFIX/bin/protoc" --gn-protoc "$WORK/out/clang_arm64/protoc"
```

The optional `--protobuf-source`, `--protobuf-ports-source`,
`--protobuf-archive`, and `--protobuf-patch` select one prepared common
Protobuf tree. The controller verifies it with its existing source producer,
checks the selected host and target package source metadata and versions, and
runs the selected host `protoc` through the scoped runtime. A local GN source
view connects Chromium's existing Protobuf build files to that tree. Changed
prepared-source identity requires a fresh output.

`--shared-abseil` and `--shared-icu` select the common installed host and
target packages through Chromium's existing unbundle shims. The controller
checks the selected package source metadata; the source view masks exactly the
headers replaced by the generated shims before any build action runs. For
system ICU, data comes from the shared ICU data library rather than a bundled
`icudtl.dat`; V8 startup snapshots are unchanged.

`--v8-source`, `--v8-ports-source`, and `--v8-pkgsrc` select and verify a
prepared common V8 tree. For its native libclang metagen, select
`--v8-metagen-libclang-so`, `--v8-metagen-bindings-dir`, and
`--v8-metagen-runtime-view` together. The files must belong to the selected
host stage, and its runtime view must resolve within that stage. The SDK
launcher scopes the runtime to the generator; the selected host, snapshot,
and target compiler arguments are passed according to the GN toolchain.
Repeat `--v8-metagen-runtime-extra` for package-owned host runtime files that
must be tracked without adding their basenames to the override view; the
producer make variable is `EMBERBSD_ELECTRON_V8_METAGEN_RUNTIME_EXTRA`.
For example, a GNU libiconv loaded by an absolute package path remains an
input while its alias is omitted from the view to avoid shadowing the Darwin
system libiconv used by another library. The alias mapping and extra inputs
are recorded in a write-on-change GN input.

`--node-source` and `--node-pkgsrc` select a prepared common Node tree and its
export; `--gyp-source` and `--gyp-pkgsrc` select the verified common GYP
source and its export for Node configure and regeneration. `--perfetto-source`, `--perfetto-ports-source`, `--perfetto-archive`,
and `--perfetto-patch` select common Perfetto. One `--pkgsrc-export STAGE` and
its `--export-patch` (the patch tool the stage was prepared with, always given
together; profile variables `EMBERBSD_ELECTRON_PKGSRC_EXPORT` and
`EMBERBSD_ELECTRON_EXPORT_PATCH`) are the only stage selection: Perfetto, OTS,
LevelDB, SPIRV-Tools, SQLite, the ML owners, the compression recipes and the
sanitizer diagnostic all read that one stage. There are no per-provider
export options.
A stage is never written after it is published, so no lock is taken.
Each producer verifies its source and recipe inputs; the local source view only
connects the selected trees. Native generator actions may select the same runtime with
`--node-scoped-runtime` and `--perfetto-scoped-runtime` alongside
`--protoc-runtime-view`. `--host-tool-runtime-view` selects a scoped runtime view for
Chromium `compiled_action` host tools, run through the same SDK launcher; it
must hold the stage libraries those tools link, and may be changed by
`reconfigure`. `--shared-undici` selects the installed target Undici
loader after checking its package ownership, source metadata and bytes; the
compiled runtime path remains `/usr/pkg`. These options do not install packages
or validate a target Electron runtime. The Electron runtime package must itself
declare its common target dependencies, including Undici.

### Hard-link mirrors in the source view

Script interpreters resolve symlinks (Python `sys.path[0]`, esbuild entry
points), so the Chromium root outside `third_party` and `third_party/blink`,
`third_party/dawn` and `third_party/devtools-frontend` are mirrored in
`source-view` as local directories of hard links (copies across devices)
instead of directory symlinks. Build scripts such as `tools/typescript` derive
the source root from their module paths and must see the view root. Verification compares entries and inodes (or
contents); only interpreter `__pycache__` directories created in the mirror are
accepted as extra entries.

### Target fontconfig

The bundled fontconfig carries Linux `config.h` values (GNU `strerror_r`) that
do not hold on NetBSD. The build selects the target sysroot fontconfig package
(`use_bundled_fontconfig = false`, Chromium's unbundle shim), like libdrm.

### WebUI node_modules

Chromium WebUI scripts (`tools/polymer/css_minifier.js`,
`ui/webui/resources/tools/minify_js.js`) import
`third_party/node/node_modules/<module>` statically. The source view mirrors
`third_party/node` and links its `node_modules` to the selected host prefix
`lib/node_modules`, which contains only Ports `devel/node-*` packages
(`postcss`, `postcss-minify`, `terser` and their runtime dependencies), one
recipe per module.

### WebUI lint selection

Chromium runs type-aware ESLint (`eslint_ts()`) and Stylelint (`stylelint()`)
inside every `build_webui()` grd chain. They ship no output and need the
eslint, `@typescript-eslint/*`, `eslint-plugin-lit`, esquery and stylelint npm
stack, which Ports does not package. Upstream has no GN argument for them, so
[gn-webui-lint-selection.patch](patches/gn-webui-lint-selection.patch) adds
`enable_webui_lint` (default `true`, upstream behaviour) to
`ui/webui/webui_features.gni`; when false both templates become plain groups
that keep their `deps`. `build-electron.py` selects `false`: applications are
selected by configuration, and an extra check needs a concrete risk or an
installed input. Re-enabling it after the stack is packaged is debt E50 in
the wiki `product/dolgi.md`.

### Chromium lib.dom typing

Chromium type-checks WebUI against its edited `lib.dom.d.ts`
(`third_party/node/patches/typescript.patch`: `innerHTML`/`src` setters accept
Trusted Types, `hidden` is `boolean`). Those edits live in the shared
`lang/typescript` recipe
([patch-internal_bundled_libs_lib.dom.d.ts](../../pkgsrc/lang/typescript/patches/patch-internal_bundled_libs_lib.dom.d.ts)),
so configure selects the ordinary host `tsc` and its native backend; the source
view carries no TypeScript copy. Its standard declarations and the shared Lit
`.d.ts` files reach `ts_library` as `--toolchain_definitions`.

For XML and common codec providers, reconfigure accepts verified package revision
updates only when both roles retain the same upstream version, library paths and
other inputs. It checks the package metadata for each role and rejects a downgrade
or incompatible changes; Ninja then updates dependencies from the new graph.

The opt-in common codec selection uses the shared dav1d, libaom, libvpx,
libopus and FLAC packages for both toolchain roles. Chromium's private AOM and
VPX worker overrides are disabled for this selection; the libraries use their
own workers. The current EmberBSD and Darwin graphs do not use the private
`libaomrc` or `libvpxrc` targets. Configurations requiring those targets,
including upstream VAAPI or Windows paths, need matching public rate-control
support in the common package owners before they can use this selection.

For PDFium, `--shared-pdf-libraries` (or
`EMBERBSD_ELECTRON_SHARED_PDF_LIBRARIES=yes` through the producer Makefile)
selects common Little CMS, OpenJPEG and TIFF for both toolchain roles. The
minimum package revisions are lcms2 2.19.1nb2, openjpeg 2.5.4nb1 and tiff
4.7.2nb2. The source view keeps the selected FreeType table when shared fonts
are also enabled and hides PDFium's replaced library sources. TIFF is linked
when PDFium's XFA option is enabled. The selection remains opt-in until the
required packages have been built and installed for both roles.

`--shared-cpuinfo` (or `EMBERBSD_ELECTRON_SHARED_CPUINFO=yes`) selects
cpuinfo 0.0.20261104 or newer for both toolchain roles. It hides Chromium's
CPUINFO sources and links the common shared library, preserving the single
process-wide initialization state used by sandboxed consumers. The selection
is opt-in and requires the matching common package in both roles.

Chromium can use the common OpenType Sanitizer source with `--ots-source`,
`--ots-archive` and `--ots-patch` (or their `EMBERBSD_ELECTRON_OTS_*`
producer variables). Prepare the source with the
[OpenType Sanitizer source owner](../../scripts/source-inputs/opentype-sanitizer/README.md)
and select its verified directory, original archive and patch tool. The
owner reads the common `--pkgsrc-export` stage. The source view retains Chromium's GN integration and font policy,
adds the source files needed by the current common release, and tracks the
prepared source receipt as a build input. Building the standalone OTS tools is
not required for this source selection.

`--shared-spirv-tools` (or `EMBERBSD_ELECTRON_SHARED_SPIRV_TOOLS=yes`)
selects the common SPIRV-Tools 2026.4nb4 static archives and matching
SPIRV-Headers for both roles. Supply `--spirv-source`, `--spirv-archive` and
`--spirv-patch` using the [SPIRV-Tools source owner](../../scripts/source-inputs/spirv-tools/README.md).
The projection keeps Chromium's labels while using the verified common private
headers and generated table for Tint. ELF linker group scripts are build inputs;
they are not installed or distributed.

`--shared-woff2` (or `EMBERBSD_ELECTRON_SHARED_WOFF2=yes`) selects the common
WOFF2 1.0.2nb4 decoder for host and target. Its upstream-compatible header
shim and role-specific library replace the bundled decoder and use the common
Brotli provider. The selection requires the matching package in both roles.

`--shared-vulkan` (or `EMBERBSD_ELECTRON_SHARED_VULKAN=yes`) selects the
common Vulkan loader and headers in both toolchain roles. The source view
hides the bundled copies and exposes the verified native registry to host
generators. The loader remains an installed runtime dependency; the Electron
distribution does not copy it. The option requires vulkan-loader
1.4.363.0nb1 and vulkan-headers 1.4.363.0 or newer in both roles.

The common LevelDB source owner can project verified `databases/leveldb` sources
under Chromium's existing LevelDB port and environment glue. Set the explicit
`EMBERBSD_ELECTRON_LEVELDB_SOURCE`, `_ARCHIVE`, and `_PATCH` inputs (and the
optional pkgsrc export inputs) for this selection. The GN target tracks the
prepared-source receipt. `EMBERBSD_ELECTRON_SHARED_SNAPPY=yes` selects the
package-owned Snappy 1.3.1nb1 headers and shared library separately for native
and target builds, through Chromium's unbundle wrapper. Source-view recovery,
role ownership and GN selection fixtures pass. Actual installed package,
production GN transition, target execution and browser acceptance remain
separate checks.
Provider and source-view stable-read regressions use the explicitly selected SDK:

```sh
for test in electron-xml-provider electron-common-ffmpeg electron-common-media-libraries \
  electron-brotli-stable-read electron-pdfium-source-view electron-sqlite-source-view \
  electron-sqlite-stable-read; do
  "$HOST_PREFIX/bin/python3.15" "probes/electron/tests/$test.py" --sdk-source "$SDK_SOURCE"
done
"$HOST_PREFIX/bin/python3.15" probes/electron/tests/electron-sqlite-provider.py \
  --sdk-source "$SDK_SOURCE" "$CHROMIUM_SQLITE"
```

These fixtures check atime-only reads and reject content or file-identity changes;
they do not replace the selected Electron source and runtime checks.
