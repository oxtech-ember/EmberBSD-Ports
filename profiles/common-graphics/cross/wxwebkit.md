# wxWidgets and WebKit source boundary

The common graphics profile selects wxGTK32 3.2.12. This is the current
maintenance release of the stable 3.2 branch. Upstream states that it preserves
the API and ABI of earlier 3.2 releases. The separate 3.3 branch is not selected.

Use the [official release asset](https://github.com/wxWidgets/wxWidgets/releases/tag/v3.2.12),
not GitHub's generated source archive. The release asset includes the upstream
submodules. Its SHA256 is
`a62719bb5e1dcc41c1a6fc1eecd499c7ee8521f70402c7b1bb3342a1e16344e0`.
The downloaded bytes match the release API asset digest. The recipe also records
BLAKE2s, SHA512 and size.

The common `x11/wxGTK32` recipe selects GTK4 on non-Darwin platforms; its
package path identifies the wxWidgets 3.2 series, not the GTK version. Darwin
retains Cocoa. The default build uses Autoconf, with the existing CMake option
available. Shared GTK4, WebKitGTK 6.0, libspelling, GStreamer, Mesa, GLU and
system codec providers supply the application stack. The GTK4 source changes
and focused runtime contracts are documented in the
[wxWidgets tests](../../../pkgsrc/x11/wxGTK32/tests/README.md).

GTK4 spellchecking uses the shared [libspelling recipe](../../../pkgsrc/textproc/libspelling/Makefile)
at 0.4.11 and [GtkSourceView 5](../../../pkgsrc/x11/gtksourceview5/Makefile)
at 5.22.0, from the official GNOME release archives. Vala is a native build
tool; these consumers do not require a target Vala compiler or its Graphviz
dependencies. The common GI provider retains introspection, while native
VAPI generation reads GIR and VAPI dependencies from the target sysroot.
Package options `PKG_OPTIONS.libspelling=tests` and
`PKG_OPTIONS.gtksourceview5=tests` explicitly enable test builds. Both complete
AArch64 packages passed the normal package/install checks and are published in
the signed current repository. Their real target GI queries passed offline
scanner replay using the checked-in dumps. Native VAPI and documentation
generation use target GIR/VAPI inputs. GUI spellchecking acceptance remains
separate from these package and generator checks.

The AI-assisted cross recipe enables pkgsrc `USE_GNU_CONFIGURE_HOST`.
The GNU configure framework supplies the selected `--build` and `--host`
tuples. Upstream then selects the NetBSD GTK toolkit and cross compiler mode.
Native Autoconf builds retain their existing host autodetection.

The target prefix contains no host libraries. The cross recipe selects an empty
`HOST_SUFFIX` for native library link names. The AI-assisted source patches keep
the upstream suffix when no value is set. They make `wx-config --libs` and
`--linkdeps` use the same configured suffix. `HOST_PREFIX`, cross detection and
the toolchain tuple stay unchanged. The PLIST uses the selected tuple prefix for
the target configuration and setup header. Native package names stay unchanged.
The NetBSD cross recipe uses the standard custom interpreter replacement for
these installed POSIX scripts. It keeps `/bin/sh` in the target package and
leaves the native build shell unchanged.

CMake consumers of the NetBSD cross Autoconf package use the real installed
POSIX configuration script in the target sysroot. Its absolute `libexec`
symlink is not executable from the build host. The common buildlink recipe
passes the regular script path through `wxWidgets_CONFIG_EXECUTABLE`. It sets
`--prefix` and `--exec-prefix` to the consumer's buildlink directory. This keeps
header and library lookup within the selected target dependencies. Native
builds and the optional CMake package configuration keep their existing paths.

The unchanged KiCad 10.0.7 `FindwxWidgets.cmake` rejects the previous provider
lookup and accepts this provider at version 3.2.12. A GCC 16.2.0 header consumer
produces an amd64 target object with the actual staged flags. The reusable
[configure fixture](../tests/wxwidgets-cmake/CMakeLists.txt) and
[header consumer](../tests/wxwidgets-cmake/headers.cpp) preserve these inputs.
These are bounded configure and header checks. Complete KiCad packaging and
installed application execution remain separate checks.

Copy the configure fixture and KiCad's unmodified `cmake/FindwxWidgets.cmake`
to an empty temporary directory. Configure that directory with the same cross
toolchain arguments and the two provider settings above. Compile `headers.cpp`
with target GCC and the staged `wx-config --cxxflags` output.

The older GCC16 configure/header checks above establish only the provider
lookup and cross flags they exercise. Full GTK4 library, installed package and
GUI acceptance remain separate from those checks.

## WebKitGTK 2.54.3

The WebKitGTK API 4.1 and API 6.0 recipes share the 2.54.3 archive.
Its SHA-256 is
`2779c1b46f88762e8400650271ba14452dc4e30b37059981552d8b562b7d0862`.
The source check verifies the API 4.1 and API 6.0 library versions.
[Official source archive](https://webkitgtk.org/releases/webkitgtk-2.54.3.tar.xz)

On EmberBSD AArch64, the API 6.0 MiniBrowser loaded a page over HTTP.
JavaScript changed the page content and sent the result to the test server.

## Earlier checks for WebKitGTK 2.54.2

For 2.54.2, the recipes shared the official
[WebKitGTK 2.54.2 release](https://webkitgtk.org/2026/10/23/webkitgtk2.54.2-released.html),
patch directory and distinfo. The archive SHA256 is
`a76345b391bef6211fb5ab6cfab2e86b285d18cda17cbb9ade595f1252b86065`.
The bytes match the publisher's checksum file. This does not establish
verification of the separate detached signature.

The shared patch set retains
the X11 macro, numeric classification, DMA buffer and platform JIT boundaries.
Upstream already supplies the old round-even and process-launch fixes.
The ARM64 patch now calls GCC's real instruction-cache synchronization builtin.
It does not replace an unsupported-platform error with a warning.

GTK API 4.1 and API 6.0 keep their shared source version and separate libraries.
The actual API 6.0 install output for 2.54.2 contains
`libwebkitgtk-6.0.so.4.19.5` and `libjavascriptcoregtk-6.0.so.1.8.9`.
The complete AArch64 package passed installed PLIST and package checks and
was installed into the target sysroot.

API 6.0 C/C++ compilation has completed for AArch64 with the selected Clang
SDK. The real JavaScriptCore, WebKit and WebKitWebProcessExtension scanner
queries ran on EmberBSD; all three commands then passed replay without a VM
using the checked-in [GI dumps](../../../pkgsrc/www/webkit-gtk60/files/gi-dump/NetBSD-11.0-aarch64).
The package and its runtime dependencies are available in the signed current
repository. The final packaging retry reused the compiled payload and refreshed
dependency metadata without C++ compilation. WebView runtime acceptance remains
separate.
The GCC16 and Skia locale results below retain their narrower 2.54.1 scope.

The recipes require C++23 and Ninja and use the compiler family selected by
the SDK configuration. Canonical X11/Wayland, GL, video,
WebAudio, WebRTC, introspection, documentation and existing options remain.
The inherited default keeps JIT off and the C loop on. The cache-flush source
check does not establish that a complete modern JIT build works.
Release C and C++ flags use `-O2 -DNDEBUG` to keep the WebKit cross-build
optimized while avoiding the excessive compile cost of `-O3` on large unified
source files.

## Native generators and target queries

The shared WebKit source skips Apple SDK initialization for an explicit
non-Apple target, including GTK and WPE cross builds.
The release otherwise selects that initialization from the Darwin build host
before `project()` can load the target platform. A Darwin-to-NetBSD GTK
configuration then fails despite an explicit `PORT=GTK`.
The AI-assisted repair retains native initialization and all five Apple
system names documented by CMake. It does not infer a target from the host.
Run `tests/webkit-port-sdk.py --help` from the common graphics profile for
the source-prefix regression. It executes the real SDK module before and
after the repair. Full configuration and packaging remain separate checks.

Build scripts use native `TOOL_PYTHONBIN`, the selected `${RUBY_NAME}` below
`TOOLBASE`, and native gperf. Both current and legacy CMake Python variables
receive the native interpreter. Ruby uses CMake's `Ruby_EXECUTABLE` spelling.
Build-only shebang replacements retain that separation. No installed target
script acquires a private native interpreter path.

Actual `bmake` metadata selects Python 3.15 and Ruby 4.0 for both API variants.
The upstream builtins generator passes with native Python 3.15 on all 25 inputs
from the release CMake file. The real color-table generator passes with gperf
3.3. An earlier Ruby 3.3 diagnostic produced seven builtins/bytecode outputs;
it does not validate the selected Ruby 4.0 provider. That run remains pending.

LLInt settings and offset extractors describe target layouts. Upstream Ruby
reads their ELF bytes; it does not execute them. Introspection uses the common
native scanner/compiler, ELF dependency helper and real target-query launcher.
Cross configuration rejects a missing dependency helper or launcher.
It also requires the target prefix's `share/gir-1.0` directory. Both the native
scanner and typelib compiler receive this explicit target include directory.
The compiler keeps its build directory first for generated WebKit GIR files.
Native configuration does not receive this cross-only include path.
The cross build also sets `GI_GIR_PATH` to the target GIR directory.
The native gi-docgen 2026.1 reader uses this upstream environment selector
for dependency lists and API reference generation. Generated build-tree GIR
files keep their explicit first search path. Native documentation is unchanged.
This AI-assisted recipe binding changes no target code or ABI.
The configure and build environments select the common Python query launcher.
In replay mode, WebKit reads the recipe's stored GObject data for the selected
source version and target ABI. Each namespace XML file is an input to its GIR.
When an XML file changes in a configured build, Ninja updates the affected GIR
and its dependent typelibs. The cross-bulk builder checks the recorded inputs before it
reuses a work directory. Replay requires the native tools and target GIR directory. To collect missing data on an EmberBSD target, configure capture mode.
See [GObject introspection dumps](gi-dumps.md).

`tests/webkit-gi-launcher.py` checks the release FindGI module and pkgsrc
configuration for both APIs. It verifies the replay input edges and the native,
live and capture configurations using CMake and Ninja.

The recipe removes the separate older `devel/libatomic` runtime dependency.
Its cross preflight verifies the actual GCC16 driver, literal target triplet,
staged library identity and target ELF ABI. Upstream atomic link checks remain.
On the actual AArch64 compiler, the upstream atomic test fails without libatomic
and links with the common GCC16 `libatomic.so.3`. Wrong-target and base-provider
controls reject their inputs. Full WebKit wrapper generation remains gated by
its ordinary dependencies; the present environment stops on missing x11-links.

## NetBSD numeric locale

Skia's NetBSD locale scope owns a genuine `newlocale` result and stores the
active scope in thread-local state. It restores the previous scope before
freeing the current object. Locale creation failure remains fatal. Scoped
formatting and parsing use the actual NetBSD `*_l` APIs. Other platforms keep
their existing locale implementation. This does not change process locale or
claim control over external libraries and asynchronous tasks.

The contract exercises actual SkString, SkSL string and SkParse APIs, nested
scopes, short/heap formatting and two concurrent workers. All 13 selected
source units compile with native and AArch64 GCC16. Native execution and strict
Memcheck pass with zero errors and no live allocations. The extra adapted
output/debug/JSON units are compiled, not exercised by this runtime contract.

Clang 19 analyzes the six changed callsite units without diagnostics. GCC16
retains reference-count, abort-path and exception-path warnings also found in
the original translation units. The JSON writer adds a modeled exception from
C `vsnprintf_l`; its normal return still reaches `va_end`. These raw warnings
remain visible. Cppcheck 2.22 cannot complete the actual target-header parse,
including a retry on genuine preprocessed inputs. This is not a clean full
static-analysis result or coverage of arbitrary formatting failures.

Target execution exposed a separate global-locale mutation in GCC16's generic
C++ numeric conversion. The [common runtime source repair](../../development-toolchain/locale.md)
passes its actual target before/after contract. The normal
`gcc16-runtime-16.2.0nb3` package and its matching development headers are now
installed in the AArch64 SDK. All 13 Skia units were rebuilt against the actual
new `bits/c++locale.h`; compiler dependency output verifies the selected header.
Native API output remains unchanged and strict Memcheck again reports zero
errors and no live allocations.

The rebuilt Skia contract also passes in EmberBSD 11 AArch64 with the normally
installed nb3 runtime and genuine `fr_FR.UTF-8` locale data: formatting, parsing,
nested scopes, both concurrent workers and ambient-locale restoration pass.
The transferred executable and all installed runtime payload entries were
hash-verified; execution used the installed loader paths without a library
search override. This accepts the exercised Skia APIs with the repaired runtime.
The extra output/debug/JSON units remain compile-only; whole Skia, WebKit and
GUI acceptance remain pending. The earlier no-op and unrepaired-runtime failures
are retained as causal evidence.

Run the bounded source and locale checks with genuine tools and a new output:

```sh
DIGEST=/native/bin/digest ruby profiles/common-graphics/tests/webkit-source.rb \
  /pinned/pkgsrc /downloads/webkitgtk-2.54.3.tar.xz \
  /cross/bin/aarch64--netbsd-g++ /sdk /new/source-check
NATIVE_CXX='/native/bin/g++ -B/usr/bin/' \
  ruby profiles/common-graphics/tests/webkit-locale/build.rb \
  /downloads/webkitgtk-2.54.3.tar.xz /cross/bin/aarch64--netbsd-g++ \
  /sdk /new/locale-check
```

The native locale test requires a genuine comma-decimal locale. Set
`COMMA_LOCALE` if its name differs from `fr_FR.UTF-8`. `MEMCHECK` can select the
actual native Valgrind command. The helper does not deploy or run target code.

For E14, compose the entire [common media profile](../../common-media/README.md):
GStreamer 1.28.9 and FFmpeg 9.0.2. Core, plugin families and shared version
metadata must change together. A partial plugin overlay would mix versions.
This checkpoint supplies source recipes and bounded checks; full dependency
composition, configure, packages, installed GI and GUI workflows
remain required.
