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

## WebKitGTK

API 4.1 and API 6.0 share the [source recipe](../../../pkgsrc/www/webkit-gtk41/Makefile.common),
patches and checksums. Keep the two [source entries](../sources.tsv) identical.
Use the [official release archive](https://webkitgtk.org/releases/).
Keep the library lists separate because the two GTK APIs have different ABIs.

The source test reads both ABI pairs from the release CMake files.
It compares the library names with both packing lists.
It also checks the AArch64 instruction cache and atomic operations.
The target uses the compiler cache synchronization builtin.

Test the installed API 6.0 MiniBrowser on EmberBSD.
Load a page from a local HTTP server. Have JavaScript change the page content
and send the result to that server.
Use the [AArch64 introspection data](../../../pkgsrc/www/webkit-gtk60/files/gi-dump/NetBSD-11.0-aarch64)
for repeat builds. Collect new data for a new release.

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

Use the selected native Python, Ruby and gperf for the builtins, bytecode
and color table generators. Check the generated output during the package build.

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

The cross check uses the Clang target and the target sysroot.
The upstream atomic test must link inline or use the SDK compiler-rt provider.
The AArch64 source test verifies inline operations and rejects the wrong target.

## NetBSD numeric locale

Skia's NetBSD locale scope owns a genuine `newlocale` result and stores the
active scope in thread-local state. It restores the previous scope before
freeing the current object. Locale creation failure remains fatal. Scoped
formatting and parsing use the actual NetBSD `*_l` APIs. Other platforms keep
their existing locale implementation. This does not change process locale or
claim control over external libraries and asynchronous tasks.

The locale test exercises SkString, SkSL and SkParse with nested scopes
and two concurrent workers. It builds 13 Skia units for each platform.
The target dependency file must select the libc++ locale header in the sysroot.
On Darwin the native test uses AddressSanitizer with leak detection.
On other hosts it runs under Valgrind Memcheck. Set `MEMCHECK` for a different
Valgrind path. Set `COMMA_LOCALE` to an installed comma-decimal locale
if `fr_FR.UTF-8` is unavailable.

Run the checks from the Ports root. Select the SDK tools on PATH.
Set `ARCHIVE` to the pinned release archive, `SYSROOT` to the target sysroot
and `CROSS` to the directory with the AArch64 tools. Use new output paths.

```sh
DIGEST="$SDK/bin/digest" "$SDK/bin/ruby40" profiles/common-graphics/tests/webkit-source.rb \
  upstream/pkgsrc "$ARCHIVE" "$CROSS/aarch64--netbsd-clang++" "$SYSROOT" "$OUT/source"
NATIVE_CXX="$SDK/bin/clang++ -fuse-ld=lld" \
  "$SDK/bin/ruby40" profiles/common-graphics/tests/webkit-locale/build.rb \
  "$ARCHIVE" "$CROSS/aarch64--netbsd-clang++" "$SYSROOT" "$OUT/locale"
```

Run the target contract on EmberBSD with the same locale.
Select the [common media profile](../../common-media/README.md) for the
GStreamer core and plug-ins. Update all plug-in families together.
