# Current common build tools

A native build on top of the channel packages needs
[these settings](native-channel-packages.md).

The shared Chromium Web Serial patch connects NetBSD `ucom` inventory through
read-only drvctl and validates the opened device instance before serial I/O.
It requires the EmberBSD kernel `device-instance-id` property. Electron and
Chromium consume the same patch; target runtime and FC acceptance remain pending.

Native Darwin libxslt locates extension modules relative to the loaded library;
`LIBXSLT_PLUGINS_PATH` remains an explicit override.
`tests/libxslt-darwin-selection.py` checks native and target package revisions;
`tests/libxslt-plugin-relocation.py` exercises the moved native package.

Native BSDinstall selects its shell and strip provider from its own installed
prefix when those tools are siblings. Direct paths, PATH lookup and symlinks
resolve the executable before selecting those providers; an explicit STRIP
override retains the upstream behavior. Cross-built BSDinstall keeps donor
defaults. The initial bootstrap manifest still supplies its absolute selected
commands and does not enable executable-relative resolution.

`tests/bsdinstall-recipe-selection.py` checks real native and target recipe
flags; `tests/bsdinstall-relocation.py` exercises a built native binary after
relocation, including shell, strip, overrides and missing-provider failures.

The Darwin SDK build of S/Key uses `/etc/skeykeys` for the command-line tools
and static library clients. The package installs an empty example in
`share/examples/skey/skeykeys`. The administrator manages the system database
and its root-only access. A source build can select a different directory with
`PKG_SYSCONFDIR.skey`.

Native Darwin libgpg-error resolves locale, error descriptions and prefix-local
system configuration relative to their owning image; an explicitly external
configuration directory remains unchanged. The moved-prefix runtime fixture
`tests/gpg-error-darwin-relocation.py` checks the library, CLI and custom
allocator; `tests/gpg-error-darwin-selection.py` checks native and target metadata.

SPIRV-Headers, SPIRV-Tools and glslang build or install their production
artifacts without compiling upstream test executables by default. To build their separate test
graph, select `tests` in the corresponding `PKG_OPTIONS.spirv-headers`,
`PKG_OPTIONS.spirv-tools` or `PKG_OPTIONS.glslang`; running the tests remains a separate action.
The package metadata selection is checked by `tests/shader-test-selection.py`.

`scripts/cross-bulk.sh build` also runs `package-install` for each selected
node, including native nodes: it installs the resulting package into the
selected host prefix. Coordinate its package database and prefix with other
consumers before running it; `CROSS_BULK_JOBS` controls concurrent packages,
which share one jobserver with a token per CPU.

`scripts/cross-bulk.sh package-install PKGPATH STATE` rebuilds and installs a
selected target package from its retained pkgsrc work directory. Add `@native`
to `PKGPATH` to rebuild a native host-tool package from its retained work
directory; the controller records that result under the native node in the
saved order. Both forms preserve the selected work directory for retry.
Stage-local recovery checks existing phase-cookie package identities before
resetting package staging. A numeric `PKGREVISION` change for the same package
and upstream version can reuse compatible extracted/configured objects; an
upstream or package-base change is refused before the work directory is touched.
The normal build path still applies pkgsrc's ordinary version guard. A bulk
`build` never takes this path by itself: it retires successful work
directories and stops on a kept one whose revision changed; see
[the cross-bulk reuse key](cross/docs/reuse-key.md#reuse-key).

Pkgsrc `repackage` re-enters its build barrier after cleaning a work directory
for a changed package revision. `tests/pkgsrc-repackage-revision.py` checks a
real package rebuild, selected make settings and the new package payload.

The package writer omits flag fields that contain the work directory or cross sysroot.

`bmake repackage-metadata` explicitly repackages an already completed build
when the operator has verified that its compiled inputs, toolchain and ABI remain
compatible. The current recipe's package dependency declarations may change; the
mode refreshes their metadata but does not determine whether a new dependency
changes compiled inputs or ABI. Such changes require a normal rebuild. Hold
exclusive ownership of the work directory for the entire operation. When a
requested barrier target can build or install,
an empty `MAKE_JOBS` is resolved once through the selected SDK
`scripts/resolve-jobs.py`; a positive value supplied by the caller is passed
through. Source-only targets do not invoke the job resolver. The opt-in mode
requires an absolute selected SDK Python through `EMBERBSD_REPACKAGE_PYTHON`; it defaults to
`EMBERBSD_HOST_PYTHON`, then `EMBERBSD_CROSS_BUILD_PYTHON` when available.
Extract and build identities, and configure identity
when applicable, must agree on the same package and upstream version; only the
numeric pkgsrc revision may differ. The mode preserves compiled objects and their
original identity, refreshes pkgsrc dependency metadata, reruns installation and
its hooks, and performs normal PLIST, metadata and package checks. Stage-local
recovery refreshes the same metadata when the package revision changes. A failed
install or package leaves the build objects available for a retry; a partial
stage or failed package is not a result. The
installed package is not replaced by this target. For an ordinary `package`
with existing work, pkgsrc checks the recorded package name before compilation.
A changed revision starts a clean build of that package. A completed build of
the same revision keeps its archive.

`tests/pkgsrc-repackage-metadata.py` combines the prepared export with its
pristine upstream pkgsrc source, applies the barrier and metadata patches in a
small isolated overlay and exercises a package without compiling C. It checks
identity refusals before cleanup, a changed PLIST and revision without
rebuilding, install and PLIST failures, retry, ordinary revision rebuilds,
source-only target behavior, automatic job resolution, and explicit job
pass-through. Pass the existing exported pkgsrc, native makeconf, bmake, patch
executable, upstream pkgsrc source, SDK source, barrier patch and metadata patch
via the script's options.

NetBSD cross packages use the target `PKG_CREATE_USERGROUP` setting for
service accounts. The default is `YES`. A target administrator can override it
when running `pkg_add`. An unprivileged build uses its own account policy
when a recipe needs users or groups on the build host. For a polkit archive,
`tests/cross-install-scripts.rb PACKAGE NEW_OUTPUT [YES|NO]` checks the
selected default in the generated installation script.

Generated pkginstall fragments, INSTALL/DEINSTALL hooks and rc.d scripts track
changes to `mk/pkginstall/bsd.pkginstall.mk`. Rebuilding package metadata after
that shared input changes refreshes their substitutions without recompiling the
payload. This dependency does not track arbitrary changes in mk.conf or recipes.
`scripts/tests/pkginstall-substitution-regeneration.py` checks the real rules and
templates with explicit selected tools, including stale, regenerated, empty-hook,
rc.d and no-op cases; run it with `--help` for the required paths.

GNU gzip has an explicit bootstrap Info phase. `EMBERBSD_GZIP_DEFER_INFO=yes`
keeps `gzip.info` while omitting registration hooks and their dependency on
`pkg_install-info`; it defaults to `yes` for the initial Darwin bootstrap and
`no` elsewhere. The explicit `yes` override is an intermediate bootstrap mode.
That phase retains pkgsrc's configured Info directory and sets Automake's
`AM_UPDATE_INFO_DIR=no` during installation. It installs the manual without
creating an untracked Info index or invoking a host `install-info` program.
After the provider is installed, select `EMBERBSD_GZIP_DEFER_INFO=no` for the
full package. When changing this phase in an existing work directory, run
`invalidate-makevars` with that selection first. Later phase caches also retain
`_USE_TOOLS`; removing only `.tools_makevars.mk` does not refresh the provider.
Use a separate make invocation after invalidation. Check that `INSTALL_INFO`
names the selected provider. Then invalidate the generated install scripts in
`.pkginstall` and their `.pkgdb` copies. Run `pkginstall` before
`repackage-metadata`; the build-skipping repackage target does not run
`pkginstall`. Keep the original compiler configuration and compiled objects.
Verify the regenerated dependency and nonempty Info provider in the hooks
before publishing that full package.
`tests/gzip-info-phase.py` checks both defaults, the explicit full phase and
Info registration/removal with the selected provider. It also checks the cached
phase transition, the stale-hook negative control and preservation of objects
and build cookies. Pass `--gzip-build` with
a configured gzip tree to check its real Info installation target and retained
file bytes. Package installation and removal are checked separately with the
resulting archive.

GNU make resolves a selected pkgsrc `mksh` or `pdksh` beside its own canonical
executable before processing `-C`. Moving the native prefix, invoking the GNU
alias or using a symlink therefore preserves the selected shell. An explicit
`SHELL` assignment keeps its normal precedence; a missing provider does not fall
back to the producer prefix or the system shell. Run
`tests/gmake-executable-shell.py --gmake /absolute/gmake --shell /absolute/mksh`
against the built binary to exercise recipes, recursion, `.ONESHELL`, failures,
relative and empty PATH entries, symlinks, `-C`, spaces and explicit overrides.

Native Bash on Darwin and Linux locates its installed `bin/bash` before
locale setup. The Darwin loader or Linux `/proc/self/exe` supplies the path.
The shell resolves symbolic links and uses this prefix for message catalogs
and the optional Bash debugger. If `PATH` is unset, an ordinary user gets
the SDK `bin` and `sbin` first. Root keeps system commands first. Bash
preserves an explicit `PATH`, including an empty value. A change of user or
group identity prevents these SDK defaults. Cross builds keep the target paths.
The installed `lib/bash/Makefile.inc` uses the current build directory and
the SDK `bsdinstall` command. It accepts the loadable developer's compiler
and linker flags. The probe checks this file for the previous prefix.

Run the following check from this profile with the previous SDK unavailable.
Set `SDK` to the moved copy and `OLD` to the original prefix. Select a UTF-8
locale available on this host. The probe starts Bash with an empty environment
and checks aliases, explicit paths, the debugger and a test translation.
The translation check requires NLS and the SDK `msgfmt`. Omit `--locale`
for a build without NLS. Omit `--client` for a standalone Bash package.

```sh
"$SDK/bin/python3.15" -IBS tests/bash-executable-prefix.py \
    --prefix "$SDK" --forbid-prefix "$OLD" --locale fr_FR.UTF-8 --client
```

On Darwin, Ninja likewise resolves the selected `mksh` or `pdksh` beside its
canonical executable instead of embedding the producer prefix, so a relocated
host package keeps a working command shell. A missing provider fails in
`posix_spawn` rather than falling back. Other systems keep `/bin/sh`. Run
`tests/ninja-executable-shell.py --ninja /absolute/ninja --shell /absolute/mksh`
against the built binary to exercise commands, failures, symlinks, relative
PATH entries, `-C` and spaces.

GNU M4 accepts `M4_SYSCMD_SHELL=@executable_path/NAME` and resolves the single
file `NAME` beside its canonical executable when `syscmd` or `esyscmd` first
runs, so a relocated prefix keeps its shell. The Darwin bootstrap profile
selects `@executable_path/mksh`. An unresolvable executable is fatal and a
missing shell fails the command; neither falls back to another shell. Absolute
values keep upstream behavior. Run
`tests/m4-executable-syscmd-shell.py --m4 /absolute/gm4 --shell /absolute/mksh`
against the built binary to exercise both builtins, exit statuses, symlinks,
PATH and relative invocations, spaces and the missing-provider failures.

The M4 recipe keeps the release manual in native and cross builds. Its source
patch preserves the usage text, so the pre-build hook updates only the manual's
timestamp. It rejects a missing or empty manual. Run
`sh tests/m4-manpage.sh EXPORTED_PKGSRC BMAKE SHELL NEW_WORK` to check the
exported hook's freshness, unchanged content and refusal behavior.

The [Mach-O metadata resolver](macho-metadata.md) uses selected structural tools.
It does not require libmagic or create a file/libtool bootstrap cycle.

[Berkeley DB language tags](db4-libtool.md) keep configured C/C++ commands
usable when libtool's compiler contains fixed language-mode arguments
(db18 now; the db4 recipe was removed with the old Berkeley DB versions).

Package size generation skips empty batches with either GNU or BSD `xargs`.
The shared recipe uses the selected shell and preserves each command argument.
It does not run `pkg_info` without package names or count the working directory.
Run `tests/pkgsrc-empty-size.py --pkgsrc EXPORT --tools SDK_BIN --work NEW_DIRECTORY`
with SDK Python. The test runs the exported recipes with selected SDK tools.
It checks empty inputs, spaced file names, duplicate dependencies and batches over 256 names.
It uses a data fixture for `pkg_info`; it does not change the installed package database.

The [complete initial libnbcompat route](libnbcompat.md) uses the canonical
recipe, DB implementation, and selected SDK tools. It shares configure
diagnostics with GCC and retains a separate finite component acceptance.

The [common Brotli and c-ares sources](brotli-cares.md) select the current
1.2.1 and 1.34.9 security releases. They keep the inherited recipes and
CMake policy. Source checks pass; native packaging and consumer checks remain
separate.

The [common GNU utility sources](gnu-utilities.md) select diffutils 3.12 and
findutils 4.11.0 with ordinary NLS preserved. Finite initial source specifications
build only the tools needed before full package installation. Source and runtime
acceptance remain separate.

The [shared bmake source update](bmake.md) selects stable 20260912 in the
existing vendor owner. Bootstrap and the ordinary package retain one payload,
all upstream tests and the existing pkgsrc mode override. Source checks pass;
builds and installed tool acceptance remain separate.

The [shared libarchive source update](cross/libarchive.md) selects 3.8.11 for
libarchive, bsdtar and the package-tools vendor route. Original NetBSD source
imports preserve the complete upstream tests and the existing common-zlib delta.
Package builds and installed consumer acceptance remain separate.

The [Flex epsilon-closure repair](../../probes/flex-nfa/README.md) replaces
recursive graph traversal with a bounded worklist. Native GCC16 packaging,
all 114 upstream tests and installed scanner consumers pass. Instrumented
memory execution and cross-package acceptance remain separate.

The [ICU package policy](cross/icu.md) keeps native packaging complete
and separates cross runtime files from an exact matching target SDK on the
development host. Target package and runtime acceptance remain separate.

The [Boost cross roles](cross/boost.md) keep one canonical 1.93.0 provider.
Native b2 uses the selected target GCC wrappers and explicit NetBSD ABI
properties. Native engine and complete GCC16 AArch64 packages pass, including
ICU build integration, causal source graphs and three assembly objects. The
installed [API consumer](cross/boost-api/README.md) retains a separate target
execution gate.

The [CMake Xcode header check](tests/cmake-xcode/README.md) keeps the complete
Xcode generator and project-opening API available to native GCC16. The common
recipe uses the LaunchServices header without unrelated Apple Blocks headers.
Paired full-module compilation and its API reference pass. Full package and
generator acceptance remain separate.

On native Darwin, the CMake recipe also binds each selected pkgsrc libarchive,
libuv and curl header/library pair to its buildlink prefix. SDK or unrelated
framework discovery cannot replace half of a selected provider. Built-in
providers, cross builds and other hosts keep their existing search policy.
The repair is AI-assisted EmberBSD work, not submitted upstream.
The focused [provider check](tests/cmake-darwin-providers.py) replays the six
fields from a real failed cache, then applies the extracted recipe policy.
Use its `--help` for explicit CMake, GCC16, source, prefix and SDK inputs.
It checks native/built-in/cross policy, real Find modules, the missing-symbol
link failure and coherent header/runtime versions. A cache replay is not an
independent discovery baseline. No full-package or memory-safety claim follows.

The native CMake bootstrap uses the selected shell's absolute build path.
Its executable is in `Bootstrap.cmk`, outside the installed prefix's `bin`.
Installed CMake retains executable-relative shell selection and rejects a
missing provider. Run `tests/cmake-bootstrap-shell.sh` with the bootstrap CMake,
selected GNU make and shell paths to check generation and recipe execution.
The test requires that no shell exists beside the bootstrap executable.
Use `tests/cmake-relocatable-shell.py` for the installed relocation checks.

Native CMake consumers and the CMake bootstrap use the selected pkgsrc
AR, RANLIB, NM, STRIP and LD roles. The common policy requires each real
build input to be an existing absolute executable. This CMake policy skips
tool and SDK-directory checks for source-only fetch, checksum and distinfo
goals. Default builds and mixed goals such as `fetch configure` retain the
checks. The policy preserves compiler and
archive wrappers; their generated paths reach the corresponding CMake cache
entries. Cross builds retain their existing toolchain routing.
The AI-assisted [metadata check](tests/cmake-binutils.py) covers modern and
legacy CMake routes, both wrapper implementations, invalid inputs, export
patch order and bootstrap argument forwarding. It runs no compiler or CMake
configure command. Full builds and archive execution remain separate checks.
The [source-goal check](tests/cmake-source-goals.py) exercises that boundary
with an explicitly selected `--bmake` and temporary `--work` directory.
Native Darwin maps the selected `OSX_SDK_PATH` to `CMAKE_OSX_SYSROOT:PATH`.
The input must be an existing absolute directory. The SDK producer must set
the selected path before pkgsrc configures or builds a package. Earlier raw
pkgsrc SDK
discovery remains outside this binding. This keeps the final CMake
bootstrap configuration and ordinary consumers on the same selected SDK.
Upstream forwards that value to nested `try_compile` calls. Linux, NetBSD and
cross builds keep their current sysroot routing. Deployment flags stay under
the existing producer policy.

Native Darwin also requires `EMBERBSD_DARWIN_INSTALL_NAME_TOOL` and
`EMBERBSD_DARWIN_TAPI` to select existing absolute executable files.
`EMBERBSD_DARWIN_TAPI_KIND` must be `apple` or `llvm-readtapi`. The SDK producer
selects and qualifies these tools. Recipes do not duplicate its provenance
or acceptance policy. An initial scoped bootstrap can select copied Apple
tools. The final SDK can select its own `llvm-install-name-tool` and
`llvm-readtapi` from the common LLVM recipe. For native recursion from a
Ports host prefix, the generated host toolset include selects those prefix
tools ([native toolset](cross/native-toolset.md)).

The common CMake recipe retains its text-stub feature. The common Darwin rule uses
fixed Apple or LLVM arguments. Apple TAPI receives `stubify -isysroot`;
`llvm-readtapi` receives `--stubify`. Both receive the explicit output and
input paths. The selected cache entries prevent implicit TAPI or install-name
program discovery. No arbitrary command string is accepted.
Native policy appends the selected tools and TAPI kind to
`CMAKE_TRY_COMPILE_PLATFORM_VARIABLES`. It preserves package-added entries
and forwards the list itself for deeper children. `CMP0137` defaults to `NEW`
so project signatures also receive these values. A preset
`CMAKE_TRY_COMPILE_NO_PLATFORM_VARIABLES` causes an explicit error. Packages
that later set `CMP0137` to `OLD` or disable platform forwarding are outside
this contract and need separate repair.
The [Darwin tool check](tests/cmake-darwin-tools.py) covers quoted paths,
missing and invalid files, finite kinds, native/cross guards and source patch
replay. It does not execute either stub generator. Actual dylib and framework
checks remain required after LLVM builds. Other binary utilities and
compiler-specific IPO archivers need separate qualification.

The paired [Tcl/Tk 9.1 recipes](cross/tcltk.md) retain bundled extensions,
system SQLite and ZipFS. Tcl's ordinary native GCC16 package and host
generator contract pass. Platform branches, metadata and SQLite symbol
ownership pass causal checks. Full upstream tests and strict memory checks
retain documented failures; target GUI acceptance remains separate.

The [cwrappers archive repair](cross/cwrappers-unwrap.md) preserves sibling
directory paths in installed Libtool metadata. Actual native GCC16 wrapper
checks and bounded module memory checks pass; package integration is separate.

The [explicit Mach-O RPATH contract](cross/cwrappers-macho-rpath.md) keeps
only explicitly mapped loader tokens. Paired real wrapper controls preserve
ordinary path filtering. D-Bus package tests remain a separate gate.

The [RELRO link rule](cross/cwrappers-relro.md) adds the selected RELRO
flags to every wrapped executable and shared link. Recipes that ignore
`LDFLAGS` pass `check-relro` without recipe changes.

The [pkg-config sysroot contract](cross/pkgconfig.md) maps target dependency
headers and link paths to the SDK. Actual GCC16/CMake imported-target checks
preserve target runtime paths and unchanged native provider selection. Explicit
C++ imports retain the installed GCC16 runtime ABI.

The [mDNSResponder build contract](cross/mdns-build-tools.md) selects Apple's
current 2881.120.11 source and preserves the complete DNS-SD package. Target OS
selection, generator roles and a private-only logging operand are corrected.
Ordinary native/AArch64 GCC16 packages and 518 native API cases pass, including
strict Memcheck. Installed discovery and CUPS integration remain separate.

The [sysroot import contract](cross/sysroot.md#pinned-aarch64-base-and-comp-imports)
provides a pinned-manifest importer for OS-owned AArch64 `base` and `comp`
releases. It verifies provenance and hashes before isolated extraction.
The GCC16 compiler and target package remain separate inputs.

Standalone probes use [tool-version.sh](tool-version.sh) to read the release
from the LLVM, Meson or Cppcheck recipe before pkgsrc is available.
Use `sh profiles/common-build-tools/tool-version.sh llvm` from the Ports root.
The script accepts only literal release numbers. Package builds use bmake.
Set `BMAKE` and `MAKECONF` to the SDK paths. Run
`sh profiles/common-build-tools/tests/tool-version.sh EXPORTED_PKGSRC`
to compare the probe versions with the selected export.

This profile prepares Python 3.15, Meson and matching LLVM, Clang and LLD
with upstream lit and [Perl 5.44](cross/perl.md) for the
GCC 16 / LLVM 23 / Mesa 26 dependency closure. The [Python package](python.md)
cross-builds on macOS. The earlier Python 3.14.8 package passed installed AArch64
VM consumers and 21 selected upstream suites. These results do not establish
Python 3.15 acceptance. Meson/Ninja also pass installed C/C++ consumers and focused
upstream tests in that VM. The installed [LLVM 23.1.3 core](cross/llvm-api-tests.md) passes C API, bitcode and four ORC JITLink lifecycles on CM5. Its rebuilt [Mesa consumer](../common-graphics/cross/mesa-llvm2313.md) also passes V3D/llvmpipe rendering and all 38 upstream invocations there. Full Clang/LLD cross packages pass ordinary staging checks; their target execution remains separate. The export itself installs no packages.

The [Linux/GCC16 runtime and SDK split](cross/llvm-linux-aarch64.md) passes both
full builds, exact installed payload checks and C API/ORC package lifecycle
acceptance in E34 VM. Its sealed host metadata helper agrees with all 16 target
query groups and passes Mesa's production LLVM guards. The
[Mesa26 consumer](../common-graphics/cross/mesa-linux-aarch64.md) passes installed
llvmpipe rendering, all 39 target invocations and package removal/reinstallation.

The export keeps only Ruby 4.0. Its `rubyversion.mk` supports, accepts and
defaults to 4.0 alone, so no profile sets its own Ruby default and builds
without a profile, such as the Darwin bootstrap, also select `lang/ruby40`.
Recursive host generators use native Ruby and `ruby40-asciidoctor`.
On Darwin, native Ruby builds DTrace probes when Ports selects a DTrace
provider. The Darwin bootstrap requires an explicit provider. Other native
Darwin builds use Ruby's disabled-probe headers when the provider is absent.
Native Darwin Ruby uses upstream `--enable-load-relative` so a qualified
package resolves its standard library from its installed prefix. The metadata
regression is `tests/ruby-darwin-relocatable.py`; relocated runtime acceptance
is still required for a package release.
Native Darwin packages strip debug information from `ruby40`, libruby and
every installed `.bundle`. This removes compiler and build paths from Mach-O
debug symbols without removing exported symbols. The installed `rbconfig.rb`
also stores `RUST_LIB` relative to the Ruby build directory. This change does
not alter Ruby's build configuration. Set `INSTALL_UNSTRIPPED=yes` to retain
Mach-O debug information; `RUST_LIB` normalization still runs. NetBSD builds
keep their target configuration and strip behavior.
`tests/ruby-darwin-relocatable.py` checks native and cross make metadata,
expanded post-install commands, and `RUST_LIB` normalization through the built
`miniruby`.
The minimal Darwin SDK omits the optional RI database because upstream RI
names collide on case-insensitive filesystems. Explicit `ruby-build-ri-db`
remains available; that choice is not qualified for those filesystems. The
default native package is accepted with a relocated native extension check.
On Darwin, Ruby links YJIT with the selected linker without a relocatable
`ld -r` step: final executable/shared links retain the Rust archive, while
LLVM ar merges its members into static libruby. No-JIT builds keep empty
JIT link flags. `tests/ruby-jit-link-flags.py --make /absolute/host/bin/gmake
--jit-mk /absolute/prepared/ruby/defs/jit.mk` checks the prepared rules for
Darwin and ELF with JIT enabled and disabled; it does not replace runtime
acceptance. `tests/ruby-bundle-plist-order.py --bmake /absolute/host/bin/bmake
--awk /absolute/host/bin/nawk` checks longest-first gem substitutions without
external tools during metadata parsing.
The [selection check](tests/ruby-selection.py) queries actual pkgsrc metadata
without a profile, native, for each prepared cross target and for host
recursion. It also requires that `RUBY_VERSION_DEFAULT=34` is rejected and that
compiler routing and the native-only barrier stay unchanged. Ruby package
builds and target execution remain separate checks.

The common [SWIG 4.5.1 provider](cross/swig.md) retains all language backends,
839 templates and compressed CCache support. Its ordinary native GCC16 package,
upstream Python 3.15 example and closed-stderr compiler regression pass.
Strict memory checks retain upstream allocation findings; target packaging
and complete KiCad bindings remain pending.

The shared [zlib 1.3.2nb2 recipe](../../pkgsrc/devel/zlib/README.md) replaces the
vendored 1.3.1 sources with the verified current release. It preserves pkgsrc
Libtool naming and the complete gzip API. Two writer-seek repairs pass native
GCC16 regression and strict Memcheck checks. The ordinary AArch64 cross package
also passes installed VM compression, gzip, writer-seek, integrity and
removal/reinstallation checks with the runtime-only GCC16 provider.

The [bootstrap integration](cross/bsdtar-zlib.md) selects this registered zlib
package for bsdtar and pkg_install, including ordinary bootstrap. It removes
the obsolete embedded-source route. Export and native metadata checks pass.
Earlier bsdtar common-profile runtime evidence does not accept this dependency
change. Its ordinary bootstrap build and target execution remain separate.

The [ncurses 6.6nb3 cross roles](cross/ncurses-native-headers.md) separate
native generator headers and produce the target terminfo filename layout.
Full GCC16 AArch64 packaging and exact installed SDK readback pass.
Target `infocmp` reads the original database leaf and refuses damaged data.
All 15 numeric boundary values pass; paired target UBSan trap checks reject
the upstream reader and accept the repair. GUI and complete KiCad acceptance
remain separate.

Ordinary [FFTW and Readline packages](cross/docs/gcc16-installed-packages.md#installed-fftw-readline-and-ncurses)
also pass GCC16 AArch64 VM numerical, terminal input/history and package
removal/reinstallation checks. FFTW covers both precisions with pthread
and OpenMP. Readline uses ncurses 6.6; all 2899 installed terminfo entries,
including 1038 aliases, match the package and SDK. The cross-build Libtool
metadata repair remains pending. These checks do not establish KiCad acceptance.

The [protobuf 36.2 and Abseil 20260817.0 recipes](cross/protobuf.md) keep one
common runtime/SDK source provider and a separate native generator for cross
consumers. The cross protobuf runtime installs no target generator; the SDK
retains the complete development interface. Native packaging stays complete.
Source, host-tool and CMake metadata regressions pass. Abseil's ordinary package
passes both installed SDK consumers on AArch64, all 816 payload checks and
normal removal/reinstallation. The protobuf runtime package passes normal checks
and all twelve SDK payload entries; SDK packaging and target acceptance remain pending.
A bounded AArch64
source-probe regression verifies Abseil's NetBSD stack-trace repair: the same
consumer changes from zero frames to three non-null frames.

[Groff 1.24.2](../../pkgsrc/textproc/groff/README.md) includes a C23 function-prototype repair.
Its native macOS build renders the three Enchant manual pages as HTML.
The focused source check passes ASan/UBSan and preserves all errno cases.
The complete target package and graphical HTML pipeline remain unaccepted.

The common [Node recipe](node.md) uses Node.js 26.15.1 with shared dependencies
and the existing portability patches. Native and cross package acceptance remain
separate.

The shared [Rust 1.99 host package](rust.md) keeps upstream runpaths and gives
its bundled Darwin LLVM a private name. It checks actual Mach-O imports for
cargo-c/librsvg builds. Its
[target std package](rust-target-std.md) installs into the same host sysroot and passes AArch64 VM consumers.

The [macOS cross-package path](cross/README.md) uses Clang by default, with GCC16
as an explicit override, and ordinary pkgsrc packaging. GCC16 builds of
Pkgconf 3.0.7, GNU M4 1.4.21, Libtool 2.6.2 and
[Binutils 2.47nb1](binutils.md) pass package checks
and [installed AArch64 VM acceptance](cross/validation.md). Cross package
metadata, alternate-root updates and target script paths have regressions.
The cross-installed tool map scans staged text once for all host-to-target
path replacements, retaining their order and ignoring binary files. Large
data packages do not incur a separate full scan for each build tool.
`tests/cross-tool-paths.py --host-prefix /absolute/host` exercises the actual
rule, checks file contents and permissions, and counts tree traversals.
The cross-tools check also queries pkgsrc's `archivers/gzip` recipe to keep
`INFO_FILES` enabled and select the target `install-info` provider.
The [common gzip 1.15 recipe](gzip.md) keeps that
interface and all helpers. Source and export checks do not accept native execution.
Binutils includes a tested DWARF32/64 line-table repair. Its acceptance
explicitly selects GNU as/ld; migration of the bootstrap GCC16 package's
hardcoded base-tool paths remains pending.
OpenSSL cross builds select complete upstream BSD targets instead of the
build host's uname; the [cross checks](cross/README.md) keep package and runtime acceptance separate.

OpenSSL 4.1.0nb2 on Darwin resolves its standard configuration, certificate,
CT-log and provider paths relative to the loaded libcrypto. Explicit custom
configuration/module paths remain fixed; other OS branches are unchanged.
The patch reuses upstream's one-time path initialization and keeps all files
in the normal package. Run [the runtime check](tests/openssl-relative-runtime.py)
with Python from a disposable relocated SDK; the CT fixture never replaces an
existing configuration file. Darwin arm64 packaging, Clang analysis of the three
changed C units, Python HTTPS, certificate lookup and dynamic legacy-provider
loading pass with producer-prefix reads denied. Other hosts and target
runtime execution are not established by this check.

The `sdk-bootstrap` roots include mksh and bootstrap-mk-files for ordinary
package configuration scripts, plus Mozilla public trust data. Python's
`no-test-modules -x11` options keep the first runtime small without trimming
an installed package. Fetch 1.9nb5 reserves a new package revision for the
SDK publisher's qualified relative Mach-O packaging; source/API are unchanged.
The packaging and first-install contract belongs to
[SDK](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/bootstrap-client.md).

The NSS 3.132 and NSPR 4.40 source pins use the common providers. The NSS
cross recipe selects the NetBSD target OS, architecture, release and
CPU. It builds nsinstall with the native compiler. Its narrow link branch removes target
linker flags and libraries only for that host helper. The
[host-tool regression](tests/nss-cross-host-tools.py) checks both target CPU mappings,
the native recipe path and a real Darwin link before and after the patch. It evaluates
the upstream `freebl/config.mk` Darwin guard with native and cross OS settings. It also
copies a binary payload with `nsinstall` and checks its bytes, hash, file type and mode.
It does not build or accept target NSS libraries. The upstream cross .chk skip remains;
this does not establish shlibsign or FIPS acceptance.
The [NSS runtime consumer](tests/nss-runtime/README.md) adds a bounded no-database
API check. Earlier NSS 3.129nb2 amd64 packaging and a staged physical NetBSD 11 run pass,
including checked module loading and consumer-only UBSan. Target package
installation, TLS, FIPS and a complete library memory check remain separate.
Current NSS 3.132 and NSPR 4.40 package and target acceptance remain pending.


The [cross Libtool path check](cross/libtool-runtime-paths.md) repairs an SDK
runtime path leak through pkgsrc passthrough directories. A genuine GCC16 C++
shared-library consumer verifies target RPATH and installed Libtool metadata.
Header and link-time search paths, native mappings and ABI remain unchanged.

The [built-in package root](cross/builtin-prefix.md) keeps the macOS SDK prefix
for Darwin targets only. A cross build from macOS takes base editline, gettext,
iconv, termcap, curses, xz and bzip2 from the target sysroot.
In a cross build, the cwrappers map base include subdirectories such as
`/usr/include/readline` to the target sysroot.

The [LLVM Python migration](cross/llvm-python315.md) keeps one lit provider and
updates installed Clang helper interpreters. It records package changes separately
from the original compiler build.

The profile owns full Python, Meson and
[LLVM family recipes](llvm-family.md), based on
pkgsrc `fff4deb639a1a640476203c80f752fb77b6cb14b`. It composes the established
[development toolchain](../development-toolchain/README.md) export without
changing the explicit GCC bootstrap options. The common native MAKECONF selects
the installed Ports prefix with Clang/LLVM by default. GCC requires an explicit
native-family selection. The `development-toolchain` bootstrap profile retains
its separate compiler-acquisition contract.
Standard profiles preserve the complete pinned gmake and dtc providers.
The experimental [board-firmware toolchain probe](../../probes/firmware-toolchain/README.md)
requires explicit opt-in and does not affect these exports.
The lit recipe now selects shared Python315 for native and cross packages.
Its [selection and source checks](llvm-family.md#upstream-lit-and-focused-checks)
pass on the host; target wheel installation remains separate.

The [common graphics profile](../common-graphics/README.md) composes these
tools with canonical MesaLib/libdrm source recipes. It does not change this
profile's exported package set or establish an installed graphics stack.

This MAKECONF selects installed native tools for the build host. Target
packages use a separate cross profile and sysroot. The retained
[GCC cross-package configuration](cross/README.md) is an explicit target route;
it does not change the native default or establish a Clang application runtime.

The common CMake provider uses stable 4.4.5, adapting [NetBSD pkgsrc commit
`5cd745c4794fcf99c8a789dfc750df5b89be35c8`](https://github.com/NetBSD/pkgsrc/commit/5cd745c4794fcf99c8a789dfc750df5b89be35c8).
The release, checksums and module file list apply to native and cross builds.
The recipe retains the Mach-O architecture reader repair introduced for GCC16:
header and API selection use the same macOS deployment-target guard. The
[module regression](tests/cmake-macho/README.md) documents its earlier checks
of both deployment branches and independent Mach-O fixtures; those results do
not establish GCC16 validation of CMake 4.4.5.

Native Darwin defaults use the common Mach-O load-command checker for package
requirements. It resolves each image's own runpaths to concrete providers.
This records concrete GCC16 runtime paths for ordinary `pkg_add` checks.
Unresolved inherited runpaths remain errors. Other host and cross defaults
retain their existing selection. The selected tools must provide `file`,
`lipo` and `otool`.

`tests/macho-native-metadata.py` checks the actual default selection with
BSD make. Its optional package-stage check verifies real `REQUIRES` values
without installing a package. It does not qualify a native toolset.

The [shared bundled nawk](nawk.md) keeps one tagged source and one parser
payload for bootstrap and ordinary packages. Its source and metadata gates
remain separate from compiler and runtime acceptance.

## Prepare and select

```sh
git submodule update --init --depth 1 upstream/pkgsrc
# Provide a verified source-data export at /absolute/new-pkgsrc. See the root README.
```

The destination must be new. The export rejects missing or changed patches
before it creates the destination. Original archive URLs and SHA256 are in
[sources.tsv](sources.tsv); recipes record BLAKE2s, SHA512, size and pkgsrc's
RCS-filtered patch SHA1. Meson uses its release asset, not GitHub's generated
source tarball. No archives, build outputs or local machine settings belong
in Git.

A native build's MAKECONF includes `EMBERBSD-COMMON-TOOLS-MK.CONF` after
selecting `EMBERBSD_HOST_PREFIX`, `EMBERBSD_SDK_SOURCE` and the generated
`EMBERBSD_NATIVE_TOOLSET_MAKECONF`. Use the existing
[native-prefix adapter](cross/native-toolset.md) and
[development configuration](development-defaults.md). `PREFIX` and `LOCALBASE`
must equal that prefix. Clang is the default; `EMBERBSD_HOST_COMPILER_FAMILY=gcc`
selects GCC explicitly. The SDK checks actual host compatibility and tool
containment. The profile retains native-only builds, ordinary pkgsrc wrappers,
shared Python/Ruby/Meson choices, and configurable `MAKE_JOBS`.

Only the explicit GCC branch sets `GCC_REQD+=16.2`, requires repaired
`gcc16>=16.2.0nb1` and uses the complete compiler package as a full dependency.
Its `USE_PKGSRC_GCC_RUNTIME=no` setting prevents a second `gcc16-libs` provider
and custom runtime specs; it does not select the base GCC runtime. Clang uses
the installed prefix's driver and runtime configuration, without this forced
GCC package dependency. Changing families does not establish runtime ABI
compatibility or migrate existing consumers.

Initial compiler acquisition remains in the existing bootstrap interfaces;
this profile requires installed tools. Do not use it to bootstrap its own prefix.
The historical [native GCC fixture](tests/native-compiler-selection/README.md)
passed C/C++20 compile/package/execute/remove and loaded-runtime checks on
Zero 3W A733, including the repaired nb1 package through `/etc/mk.conf`.
Those results and [compiler limits](../development-toolchain/native-validation.md)
remain GCC evidence, not Clang acceptance.

The opt-in `lang/python/pyversion.mk` guard rejects unsupported consumers
and older command-line interpreter overrides. Repair those consumers through
Ports; do not select an old interpreter or install another one beside this
stack. This source stage does not install those interpreter packages. Later
package migration must check their reverse dependencies.

Run the focused metadata regression against a prepared export:

```sh
/absolute/native-prefix/bin/python3.15 -B \
    profiles/common-build-tools/tests/native-profile-selection.py \
    --sdk-source /absolute/EmberBSD-SDK --pkgsrc /absolute/pkgsrc \
    --bmake /absolute/native-prefix/bin/bmake --darwin-sdk /absolute/MacOSX.sdk
```

The check reads actual C/C++ compiler and dependency metadata for Clang and
explicit GCC on NetBSD aarch64/amd64 and Darwin arm64. It uses SDK-selection
and compiler-query doubles, checks conflicting/foreign inputs and a stale mapping,
and performs no package build or prefix writes. Installed compiler execution,
runtime ABI and host package acceptance remain separate checks.

Check the optional host `msgfmt` selection in the generated native include:

```sh
EMBERBSD_SDK_SOURCE=/absolute/EmberBSD-SDK \
    /absolute/native-prefix/bin/python3.15 -B \
    profiles/common-build-tools/tests/native-msgfmt-selection.py
```

The test verifies that the profile pins `EMBERBSD_BUILD_MSGFMT` only when the
selected host prefix contains `bin/msgfmt`.

With the Clang family the profile sets `CPP` to the `clang-cpp` wrapper name,
as pkgsrc does for `CC` and `CXX`; the absolute `clang-cpp` stays `PKG_CPP`,
which the cpp wrapper runs with the buildlink include transforms. A package
that preprocesses headers with `$CPP`, such as gobject-introspection's
scanner, then sees `libintl.h` from gettext-lib's buildlink tree. Check it
with a native Clang MAKECONF whose prefix has the dependencies of
devel/gobject-introspection installed:

```sh
sh profiles/common-build-tools/tests/native-cpp-wrapper.sh \
    /absolute/bmake /absolute/native.mk.conf /absolute/pkgsrc /absolute/new-work
```

The cpp wrapper only preprocesses, so
`patches/pkgsrc-cwrappers-cpp-no-link.patch` gives it no MKPIE link flags;
before, clang-cpp warned about an unused `-pie` on every wrapped run. Check it
with a cross MAKECONF that enables MKPIE and has the target dependencies of
devel/glib2 in its sysroot:

```sh
sh profiles/common-build-tools/tests/cpp-wrapper-link-flags.sh \
    /absolute/bmake /absolute/cross.mk.conf /absolute/pkgsrc /absolute/new-work
```

The Clang cross profile and `mk/tools/cross.NetBSD.mk` name the target
preprocessor, `<triplet>-clang-cpp`, instead of its absolute path, and
`patches/pkgsrc-cwrappers-cross-cpp-alias.patch` makes that name an alias of
the cpp wrapper. The absolute path ran past the wrapper and its buildlink
include transforms, so `$CPP` did not find dependency headers such as
`pcre2.h`. Check it with the Clang cross MAKECONF for an AArch64 NetBSD
target whose sysroot has the target dependencies of devel/glib2:

```sh
sh profiles/common-build-tools/tests/cross-cpp-wrapper.sh \
    /absolute/bmake /absolute/cross.mk.conf /absolute/pkgsrc /absolute/new-work
```

The [Vala array copy contract](cross/vala.md) repairs a missing NULL slot
for copied nullable value arrays. Paired host GCC16 generators and the
unchanged upstream regression pass ASan/UBSan after the repair. Cross package
and target acceptance remain separate.

## Patch decisions

Original pkgsrc identifiers, ownership and upstream licenses are preserved.
Local adaptations and shell/C contracts are AI-assisted EmberBSD work;
these adaptations have not been submitted or accepted upstream.

| Python patch | Decision and reason |
| --- | --- |
| `Include_pymacro.h` | Retain NetBSD/SunOS assertion; keep the C11 branch an integer constant expression on GCC16 hosts. |
| `Lib___pyrepl_terminfo.py` | Retain NetBSD terminfo.cdb via ctypes and tmux alias. |
| `Lib_ctypes_util.py` | Retain PREFIX/X11 clang search and conditional SunOS lookup. |
| `Lib_sysconfig_____init____.py` | Retain coupled platform-only sysconfig and config-directory naming. |
| `Makefile.pre.in` | Retain install ordering, optimization levels 0/1, naming and suppression of generic libpython3.so; correct the policy description. |
| `Modules_faulthandler.c` | Drop the inherited manual-count workaround after eight actual native GCC16 initializer variants and pointer rejection pass; retain the upstream array-derived count. |
| `Modules_readline.c` | Retain selected readline portability; editline is not accepted here. |
| `Modules_socketmodule.c` | Retain conditional SunOS declaration. |
| `Misc_python-config.in` | Include the shared-library search directory for installed embedding, matching the shell script. |
| `Lib_test_test__sysconfig.py` | Check retained pkgsrc `.so` naming and actual loader acceptance on NetBSD/Linux; retain tagged loader ABI and priority checks. |
| `configure` / `configure.ac` | Retain packaging/UUID hunks; recognize NetBSD/AArch64 in both cross-host checks, preserving unknown-host rejection. |
| `Tools_build_generate-build-details.py` | Describe the target NetBSD platform, version, ABI, loader suffixes and installed static library. |

The Python PLIST adds the two upstream test modules `test_capi/test_slice`
and `test_free_threading/test_context`, each with source and optimization
levels 0/1, and removes the obsolete `idle_test/test_zzdummy_user` entries.
Buildlink's config directory matches the installed
`config-3.14` directory. No generic libpython SONAME alias is created.
The recipe uses upstream's shipped `configure`, without autoreconf;
the new cross-host cases are also maintained in `configure.ac`. Regeneration
of the inherited pkgsrc changes still needs a separate synchronized review.
The [Python cross recipe](python.md) explains the host interpreter, OpenSSL
sysroot and installed metadata adaptations. NetBSD still selects pkgsrc libuuid instead
of its system's UUIDv4-only interface.

| Meson patch | Decision and reason |
| --- | --- |
| `compilers_detect.py` | Retain only `cython-3.14`; upstream already supplies stdin language, so drop the suffix heuristics. |
| `compilers_mixins_gnu.py` | Retain conditional SunOS as-needed handling. |
| `dependencies_dev.py` | Explicit LLVM config-tool selection fails closed and cannot fall back through CMake. |
| `linkers_linkers.py` | Retain SunOS thin-archive restriction; drop unconditional rpath-link override. |
| `modules_pkgconfig.py` | Retain foreign pkg-config directory placement. |
| `scripts_depfixer.py` | Drop NetBSD ELF-fixup bypass; retain upstream install RPATH processing. |

Machine-file `llvm-config` entries retain upstream precedence over the
`LLVM_CONFIG_PATH` environment variable, including failure. Without a
machine entry, an explicit environment path must be absolute and must meet
the requested version. Missing, invalid or wrong-version tools cannot fall
back to suffixed/default tools or CMake. Native/build-machine selection may
use that environment path; a cross target uses its own machine file and
never imports the native environment selection. With no explicit selection,
upstream automatic dependency discovery remains available.

## Reproducible source checks

Save original archives in a private directory, using the URLs in sources.tsv.
The source check requires a C/C++ compiler, Python >=3.10 to run upstream
Meson, and an OpenSSL implementation with BLAKE2s support. Set `PYTHON`,
`CC`, `CXX`, `OPENSSL` or `BMAKE` explicitly when necessary.

```sh
sh profiles/common-build-tools/tests/source-profile.sh \
    /absolute/verified-distfiles /absolute/new-source-check
```

The test verifies archives and all 19 patches through actual pkgsrc
`checksum.awk`, rejects corrupted archives, unfiltered patch hashes,
missing patches and repeated application, and applies the full series
forward with zero fuzz. It checks PLIST additions and restored upstream
ELF fixup, exports exact recipes, compares unchanged GCC recipe composition,
and rejects existing destinations and unknown profiles. Logs and extracted
sources remain in the private output directory.

The shared work-reference check opens one append stream after the first
retained file. It preserves skip patterns, existing list entries, diagnostics
and failure status. Empty and fully skipped inputs do not create a new list.
Run the real BSD make and mksh regression with a stock pkgsrc input:

```sh
BMAKE=/absolute/bin/bmake MKSH=/absolute/bin/mksh python3 -B \
    profiles/common-build-tools/tests/check-wrkref.py \
    /absolute/stock-pkgsrc /absolute/new-wrkref-check
```

The regression compares actual file lists and grep diagnostics. Descriptor
offsets distinguish repeated opens from one shared append description. Printing
comments keep stdout. A pre-opened parent descriptor stays unchanged. It also
checks empty inputs, duplicate and spaced paths, skip globs, pre-existing lists,
and open/read/write failures. The inherited left-pipeline read-failure status
is recorded as it is. The test does not add a new failure-propagation policy.

The named `llvm-source` third argument checks the LLVM family, metadata,
Clang command traces and upstream lit, while comparing unchanged common
recipes. Its source/native boundaries are documented in [llvm-family.md](llvm-family.md).

The named `python-source` third argument limits a follow-up to Python archive,
canonical patch series, negative checksum/application cases, target metadata and
exact exported recipe. Set `PYTHON` to the selected SDK Python (3.12 or newer).
It explicitly excludes unchanged Meson/GCC/native contracts from its result;
omitted tests are not counted as passed. The default `all` path calls the same
current Python gate with its normal common pkgsrc export.

Actual Meson CLI fixtures exercise C++20 through a compiler proxy and ten
LLVM selection cases. Fake LLVM metadata proves tool choice/error handling;
it does not prove LLVM headers, libraries, ELF linkage or execution.
`MESON_SELECTION_CASE=missing` isolates the causal baseline: the original
pkgsrc patch accepts a missing path using `llvm-config-64`; the new patch
refuses it. The fixture preserves the actual configure statuses.

`tests/python-selection.sh EXPORTED_PKGSRC NEW_WORK` parses the actual
pkgsrc selection block with BSD make. It checks default 315, rejected old
CLI selection and unsupported/incompatible consumers. If BSD make is absent,
the source check prints an explicit SKIP. Native NetBSD BSD make has passed
the five selection cases; full package parsing/builds remain required.

The faulthandler compile gate is independently usable by a native parent:

```sh
CC=/absolute/current-cc sh profiles/common-build-tools/tests/faulthandler-macro.sh \
    /absolute/fully-patched-python /absolute/pristine-python /absolute/new-macro-check
```

It extracts the actual record/handler array and upstream count initializer,
includes the patched production pymacro header, covers optional SIGBUS/SIGILL
combinations with both actual HAVE_SIGACTION layouts, and requires pointer
misuse to fail compilation. The signal typedefs are extracted from upstream;
only the declaration-only visibility macro for unrelated prototypes is supplied.

The Darwin os_log gate checks the CPython 3.15 Apple system log guard:

```sh
GCC_CC=/absolute/gcc16 sh profiles/common-build-tools/tests/python-darwin-os-log.sh \
    /absolute/fully-patched-python /absolute/pristine-python /absolute/new-os-log-check
```

`os/log.h` uses the Clang-only `__builtin_os_log_format`. The recipe patch
disables the Apple system log when the compiler lacks that builtin. The gate
extracts the actual guard and builds the upstream call shape with GCC,
`-Werror` and `-fanalyzer`. It requires the pristine guard to fail. It prints
SKIP on hosts other than Darwin.
Host builds select the NetBSD
macro branch after their system headers; they are not NetBSD execution proof.
The sole suppressed warning covers intentionally omitted trailing record
fields, as in the production initializer. Native GCC16 passed all eight
variants and pointer rejection, allowing removal of the manual count.
LLVM23 should check the same contract. See [native evidence](native-evidence.md)
for the bounded result; this is not a native Python package acceptance.

## Initial Darwin archive tools

`EMBERBSD_DARWIN_TOOL_PHASE` defaults to `full` for native Darwin.
The explicit `initial` phase permits absent Darwin libtool, install-name-tool and TAPI selectors.
Provided selectors still require existing absolute executable files.
Compiler configuration files preserve an absent TAPI through language
initialization and reload. CMake's ordinary empty-value serialization must
not turn absence into an explicitly selected empty tool. This applies to all
seven templates that save TAPI; full and non-Darwin modes keep upstream
serialization. Explicit empty, relative, missing and non-executable selectors
remain invalid in initial mode.
It preserves the selected five binutils, sysroot and compiler routes.
Linux, NetBSD and cross routes remain unchanged.

The complete CMake build keeps its normal static-library AR/RANLIB rules.
Initial mode suppresses discovery of the three future Darwin tool outputs.
An actual install-name or RPATH update without its selected tool fails during generation.
Shared-library `ENABLE_EXPORTS` without TAPI also fails, including the global initializer.
Executable exports keep their upstream behavior.
The phase and existing package platform variables propagate through both `try_compile` signatures.
The existing default CMP0137 NEW policy and preset opt-out refusal remain required.
A later package override to OLD or platform-variable opt-out is outside this acceptance boundary.

LLVM initial mode selects `LLVM_DARWIN_ARCHIVE_TOOL=ar` without changing
the package's library configuration. The ordinary LLVM package builds and links
`libLLVM` in both phases, as required by its complete PLIST. The upstream
libtool route remains the default. Backends, options and dependencies remain
complete. The recipe exposes `LLVM_BUILD_LLVM_DYLIB` and
`LLVM_LINK_LLVM_DYLIB`, both defaulting to `ON`. The finite SDK tools-only
operation passes both as `OFF` explicitly; initial archive-tool selection
alone does not imply that scope. Those uninstalled tool outputs are not a
complete LLVM package.
The SDK controller separately owns its fixed five-target operation and exact
LLVM dependency closure.
`tests/llvm-darwin-libtool.py EXPORTED_PKGSRC MAKECONF BMAKE NEW_WORK
[BOOTSTRAP_MAKECONF]` checks
actual LLVM/Clang metadata in both phases, including the effective final CMake
dylib settings, invalid tool selections and unchanged non-Darwin/cross guards.
LLVM and compiler-rt load the pkgsrc compiler snapshot before validating
Darwin selectors; LLVM does so after its options. The optional bootstrap
MAKECONF exercises all three helper consumers (LLVM, Clang and compiler-rt)
with their actual selected `LD` without an early `PKG_LD` override, including
the compiler snapshot and forwarded `LD64_EXECUTABLE`. It invokes no package build target.
This profile does not qualify the uninstalled LLVM package or future graph nodes.

Run `tests/cmake-initial-source.py` with `--cmake-source` and `--llvm-source`
pointing to fully patched sources, and `--pkgsrc` to the same prepared export.
It checks the installed module's PLIST entry. It executes no CMake or compiler.
`tests/cmake-initial-metadata.py --help` describes the explicit owned make tuple,
contained environment, private MAKECONF and exact command-record interface.
It checks the common helper through standalone BSD make queries.
It does not run a package target or qualify the fixture as an ordinary provider.
`tests/cmake-initial/` retains operation fixtures for the later native configure gate.
The serialization regression executes the actual compiler templates and
platform policy with an explicitly selected CMake executable:

```sh
python3 -B profiles/common-build-tools/tests/cmake-initial-serialization.py \
    --cmake /absolute/selected/cmake --cmake-source /absolute/patched-cmake \
    --baseline-source /absolute/cmake-before-serialization-fix \
    --work /absolute/new-test-directory --configure-input /absolute/native-input.json
```

The optional configure input contains `arguments` (a CMake argument array)
and `environment` (the selected subprocess environment). Supply the actual
C/C++ compiler, make, binutils, Darwin SDK and initial-phase options, including
any required wrapper environment. This runs the real C-to-C++ configure and
reload with those tools; the baseline must reproduce the TAPI error. The
bootstrap binary's compiler-template input root is overlaid in the fixture;
its platform policy and compiler detection are unchanged. Without this input,
only script-mode serialization and invalid-selector controls run. The test
does not build CMake or execute a TAPI operation.
The complete native CMake package, optional-operation fixtures, installation,
LLVM output, analysis and memory checks remain separate from this regression.

Origin: EmberBSD contributors. AI assistance was used for this common source change and its checks.

## LLVM shared-stage handoff check

Run the selector regression with the selected SDK Python and SDK source:

```sh
python3.15 -B profiles/common-build-tools/tests/llvm-stage-handoff.py \
  --sdk-source /absolute/path/to/EmberBSD-SDK
```

It exercises runtime and devel partition handoff using small staged files; it
does not build LLVM or validate a target package.

## Native acceptance still required

Use staged packages and normal pkgsrc checks; do not bypass missing files,
WRKREF, RPATH, checksum, dependency or upstream test failures.

- Meson: remaining upstream groups, explicit native/cross selection against
  installed LLVM23 and a shared-library fixture with transitive PREFIX dependencies.
  Installed C/C++ consumers, basic install-RPATH and the focused upstream group
  are [accepted in the AArch64 VM](cross/validation.md).
- Common consumers: current setuptools/wheel/Cython dependencies and LLVM23
  generators. Installed Mesa26 passes the graphics profile's package/runtime
  checks; desktop consumer migration remains in that profile.

Native libpython and all C++ consumers must use the selected common runtimes.
Source/host checks do not establish those package, ELF or Mesa gates.

The [common SQLite 3.54.1 recipe](../../pkgsrc/databases/sqlite3/README.md)
replaces both the older pkgsrc provider and the former robotics-only recipe.
All consumers use `databases/sqlite3`; release selection and source-family
checksums move together. See its checks for the current acceptance boundary.

Gettext tools use the shared Tree-sitter runtime with gettext-pinned language
grammars. The target `pkg-config`, headers and library must resolve together;
gettext's configure probe checks the runtime API and grammar ABI before
building scanner backends. See the [Tree-sitter source owner](../../scripts/source-inputs/tree-sitter/README.md)
and [gettext source owner](../../scripts/source-inputs/gettext/README.md).

gi-docgen keeps case-distinct type-function pages separate on case-insensitive filesystems and carries the allocated link through generated pages and search indexes. `tests/gi-docgen-casefold-pages.py` exercises two colliding class functions, Markdown, navigation, Devhelp, and standalone search-index generation.
