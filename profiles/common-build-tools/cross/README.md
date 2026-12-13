# Cross-building common packages on macOS

Host controllers use Python 3.15 and the standard-library SDK API version 1.
Set `EMBERBSD_SDK_SOURCE=/absolute/EmberBSD-SDK`, or pass `--sdk-source` to
the controller. Run these host tools with `python3 -B`. Target run scripts
remain POSIX shell and do not require host Python on the device.
The host entrypoints handle INT, TERM and HUP. Signal exits use `128 + signal`.
Completed producer failures retain their exit status. Imports do not install
handlers. If the SDK cannot prove the producer session has stopped, it raises
`ProcessOwnershipError`. Preserve the affected work for a process audit.
The [LLVM reuse guard](llvm-reuse.md) also blocks another installation.

This profile defaults to Clang for EmberBSD/AArch64 or amd64 pkgsrc packages.
It selects `USE_CROSS_COMPILE?=yes` before the shared package defaults,
so their Darwin native block (Mach-O load commands, graphviz without gd)
stays with native builds; `tests/cross-darwin-native-defaults.sh BMAKE
NEW_DIRECTORY` checks this.
Target packages use `X11_TYPE=modular` by default. Ports supplies the X11
libraries when a selected package needs them. A target sysroot that includes
base X11 can select `X11_TYPE=native` in its make configuration.
It uses the selected native Ports prefix for host tools and the SDK's prepared
Clang application toolchain plus completed target sysroot for target tools.
GCC 16.2 remains an explicit profile choice documented in GCC-specific
sections below and in the [GCC cross compiler guide](../../development-toolchain/cross/README.md).
The retained NetBSD 11 ABI and target triplet identify compatibility,
not an upstream OS build. Follow the [sysroot provenance rules](sysroot.md).
The binary profile builds `misc/py-installer` with POSIX entry-point scripts.
For a source-built EmberBSD system that also generates Windows entry points,
set `PKG_OPTIONS.py-installer=windows-launchers` in the make configuration.
The native package and the generic pkgsrc recipe include all launcher templates.

The compiler and build tools execute on macOS; installed packages are tested
on EmberBSD. Python, Meson and Ninja are among the
[accepted target packages](validation.md). LLVM23 core also passes
[installed C API and JITLink acceptance](../llvm-family.md#cross-build-and-accepted-core)
on Zero 3W. A complete Clang-built base userland and compiler-family consumer
migration remain pending. Existing GCC16 acceptance records below describe
that separately selected implementation; they do not establish Clang runtime
acceptance.

The new [Clang builtins bootstrap](../../../pkgsrc/lang/llvm/README.runtime.md)
uses the common LLVM recipe and preliminary EmberBSD headers. It creates the
first target runtime stage; the complete Clang application runtime is separate.

Use the `common-build-tools` export from the parent profile. It preserves the
pinned pkgsrc revision and obtains original upstream archives with recipe
checksums. The cross fixes also compose into profiles based on common tools.

The export offers only Ruby 4.0, for packages and native generators alike.
Recursive host dependencies keep host compilers and paths.
`tests/ruby-selection.py` in the parent profile verifies actual selection,
target metadata, host recursion and the unchanged native barrier.
This metadata check does not establish Ruby package or target acceptance.

The [pkg-config environment](pkgconfig.md) roots target compile/link search
paths in the selected SDK. Runtime paths retain their installed target prefix.
Explicit C++ imports select the installed GCC16 runtime before the base runtime.
The real GCC16/CMake regressions also verify unchanged native discovery.

The [shared font roles](font-runtime-roles.md) keep native font compilers and
target runtime indexers separate in both package install frameworks. Actual
native/cross metadata checks retain the strict unsupported run-tool refusal.

## Prerequisites

Prepare these separate directories, outside Git:

- The selected native Ports host prefix and its generated native-tool mapping.
- A completed SDK Clang application sysroot for `aarch64` or `amd64`, and the
  matching SDK source and native host prefix used to prepare cross tools.
- For the explicit GCC profile only: a working GCC16 cross prefix and matching
  runtime provider, as described in the GCC-specific sections below.
- Host tools from the EmberBSD source tree, built on the Mac, including
  the corresponding target `install` utility.
- A pkgsrc unprivileged macOS bootstrap with BSD make, the patched package tools,
  mksh and digest. Use the exported `pkg_install-20260227nb5` recipe: it fixes
  alternate-root replacement, successful dry runs and DESTDIR-aware pkg_admin
  add/rebuild operations. It suppresses target deinstall scripts during cross
  updates and uses the shared zlib package. Its database describes host executables only.
  The bootstrap must also own native `libtool-base-2.6.2nb1` and `m4-1.4.21`
  built from the same export (`bmake -C export/devel/libtool-base MAKECONF=`
  *host*`/etc/mk.conf package`, then `pkg_add` both). Modern build-only
  `autoreconf` with `USE_LIBTOOL` declares native `libtool-base` and creates
  `libtoolize` in the normal private pkgsrc tools directory. Source generation
  uses this host tool. Target linkage retains the cross Libtool provider.
  Existing native predicates do not remove the required native version floor.
  `tests/host-libtool.sh` (in the parent profile) checks the registered native
  packages, regular provider files and a native shared-library consumer.
  The bootstrap must also own native `cmake-4.4.5nb9` built from the same export
  (`bmake -C export/devel/cmake MAKECONF=`*host*`/etc/mk.conf package-install`).
  Ports recipes set `CMAKE_REQD` to 4.4.4, and the native Mesa generator build
  requires this package. The registered native package then satisfies the
  `cmake>=4.4.4` tool dependencies of cross packages. Do not use a CMake from
  another package manager.
- `devel/ccache` in the native host prefix. `ember-sdk install --set sdk-c` installs it with the host Clang. Every Clang cross build uses it; without it the package fails with a clear message. See "ccache" below.
- A target sysroot with headers, complete base libraries and development
  files (including `libintl`), the selected compiler family's coherent runtime
  provider and target package database.
  For Info manuals, use the target base `/usr/bin/install-info` when it is present. If the target base omits it, pkgsrc supplies `pkgtools/pkg_install-info` as a target run dependency. The cross profile writes `/usr/pkg/bin/pkg_install-info` into package lifecycle scripts; it never substitutes the build-host helper.

### GCC16 runtime and OpenMP provider selection

For the explicit GCC16 profile and AArch64 or amd64 application images, select `EMBERBSD_GCC16_RUNTIME_PROVIDER=runtime`.
The [runtime-only provider](../../development-toolchain/runtime/README.md)
ships only target shared libraries and licenses. Keep headers and CRT objects
in the build-host sysroot. This choice does not install a compiler in the VM.
The runtime-only recipe accepts both architectures and rejects mismatched
target triplets, ELF machines and package metadata. Native package creation
and isolated installation pass for both synthetic target fixtures. Actual
target runtime package execution remains a separate acceptance step.
The default `compiler` provider preserves existing full-package workflows.
The providers conflict; do not register both or fabricate full-package metadata.

The `pkg_alternatives` recipe keeps native shell and `id` discovery unchanged.
For NetBSD cross packages, its installed POSIX script and generated wrappers
use the target `/bin/sh` and `/usr/bin/id`. This matches pkgsrc's cross package
script contract. The build shell and interpreter checks stay enabled.
The repair is AI-assisted EmberBSD work based on NetBSD's recipe and templates.
The [focused substitution check](../tests/pkg-alternatives-runtime.py) compares
native bytes and cross runtime paths with the actual recipe substitutions.
It creates only private host fixtures. Package and target runtime acceptance
remain separate.

For the explicit GCC16 profile, do not substitute a host package database for
the target database. The
selected target GCC runtime needs its CRT files and `libstdc++.so.7`; a
compiler executable alone does not satisfy these prerequisites. This profile
rejects building `lang/gcc16` as a consumer: its Canadian-cross package recipe
is a separate, unfinished step.

For OpenMP with the explicit GCC16 profile, also stage the matching GCC16 `omp.h` and `libgomp.spec`.
The C/C++ wrappers select that specs file through the runtime prefix.
The [real specs-selection regression](openmp-spec.md) compares the historical
base selection with GCC16 metadata and checks the resulting target ELF links.

For the default Clang profile, prepare target tools from the selected SDK
compiler and completed application sysroot:

```sh
python3.15 -B profiles/common-build-tools/cross/prepare-tools.py \
    --host-prefix /absolute/native-ports-prefix \
    --sysroot /absolute/emberbsd-aarch64-sysroot \
    --sdk-source /absolute/EmberBSD-SDK \
    /absolute/native-ports-prefix /absolute/netbsd-tools /absolute/new-cross-tools
```

The default Clang route binds compiler, assembler and linker roles from the
selected SDK toolchain and records the matching target/sysroot in `target.mk`.
The OS `install` utility comes from the generated host TOOLDIR. Missing or
mismatched runtime inputs fail before output creation. Select the explicit
GCC composition route with `--compiler-family gcc`; it links installed GCC
drivers and Binutils tools.

For a build against a separately prepared full LLVM runtime, pass
`--runtime-stage /absolute/completed-runtime-stage`. The adapter validates its
target, payload and recorded base inputs against the selected sysroot by default.
When the runtime was built against a distinct foundation, pass its path as
`--runtime-base`; this option requires `--runtime-stage`. `target.mk` records
the base that the stage was checked against: the sysroot, unless
`--runtime-base` is given. The runtime package recipes check the stage against
it again. Compiler commands
continue to use the selected `--sysroot`, and the SDK application binding uses
the explicit runtime root. The sysroot itself
is not modified. This is useful for testing a replacement before installing
it; target execution and final sysroot acceptance remain separate checks.
`tests/cross-runtime-rpath.py` checks a prepared pkgsrc C++ wrapper and real
target linker: pass `--wrapper`, `--wrapper-config`, `--runtime-stage`,
`--readelf` and a new absolute `--work`. It checks that an explicit stage
RPATH becomes a target path rather than embedding the build machine's path.

The default remains AArch64. For amd64, pass `--target amd64` before paths.
Also set `EMBERBSD_CROSS_TARGET=amd64` in the cross MAKECONF. This selects
`MACHINE_ARCH=x86_64` and the `x86_64--netbsd` compiler and CRT paths.
Unknown targets and conflicting compiler or machine overrides fail.
The selector does not prove an amd64 package build or desktop session.

An explicit C-foundation result selects the SDK's C-only tool route, including
its C compiler-rt and static unwind archive. It does not infer a smaller
runtime from the target name or fall back to host libraries. For example,
RV32 target packages use the current C-foundation result and must declare only
`USE_LANGUAGES=c` (or C/assembly-only inputs); the cross profile rejects
packages requesting other languages because their headers and runtimes are
not part of the C foundation. The ordinary full application sysroot route for
AArch64 and amd64 remains unchanged. Prepared Clang cross tools obtain their
default `MAKE_JOBS` from the selected SDK's shared CPU resolver; callers can
still override it through the ordinary make variable.

`EMBERBSD_CROSS_LIBC_MODE` independently selects target libc link behavior:
`shared` is the default and keeps the normal shared libc checks, while
`static` requires `libc.a`, rejects shared libc aliases, disables PIE, and
adds `-static` for target links. This setting is separate from the C-only
runtime selection; a C-foundation toolset does not itself imply static libc.

`EMBERBSD_CROSS_FUNCTION_SECTIONS` defaults to `no`. Target profiles that
link static C archives with section garbage collection can set it to `yes`;
the cross profile then adds `-ffunction-sections -fdata-sections` to target
CFLAGS only. Native tool builds keep their ordinary CFLAGS.

The [root certificate recipe](rootcerts.md) separates native data generators
from the explicit NetBSD 11 full-base script contract. The compiler SDK does
not need target command binaries for that data-only package.

OpenSSL uses explicit upstream `BSD-x86_64` and `BSD-aarch64` Configure targets
for NetBSD cross builds. OpenSSL 3.6's automatic `config` path reads host
`POSIX::uname` and ignores the older target environment variables. Native
selection stays unchanged. Unsupported NetBSD cross architectures fail before
the build. Assembly, shared libraries and package checks remain enabled.
The [focused regression](../tests/openssl-target.rb) uses real pkgsrc metadata
and the verified upstream archive:

```sh
BMAKE=/absolute/host/bin/bmake GMAKE=/absolute/host/bin/gmake \
    ruby profiles/common-build-tools/tests/openssl-target.rb \
    /absolute/export /absolute/cross.mk.conf \
    /absolute/distfiles/openssl-3.6.5.tar.gz /absolute/new-check
```

Run this check on macOS with a genuine amd64 GCC16 compiler and sysroot.
It compares host detection with explicit targets, checks ARM and native
metadata, rejects unknown targets, and compiles one unchanged upstream C file
through its generated Makefile. ARM has configuration coverage only. These
checks do not establish a complete package, target execution or TLS acceptance.

Native platform probes run before MAKECONF is loaded. When the launch PATH
contains only the selected prefix, pass
`TOOLS_PLATFORM.awk=/absolute/native-prefix/bin/nawk` on the bmake command line.
Pkgsrc propagates this input to recursive queries. Early probes honor it;
without an explicit selection they retain the ordinary `awk` lookup.
This does not replace the native tool mapping inside MAKECONF.

The real-recipe regression queries LLVM and Qtbase with that restricted PATH:

```sh
/absolute/native-prefix/bin/python3.15 -B -E -S \
    profiles/common-build-tools/tests/early-awk.py \
    --pkgsrc /absolute/export --makeconf /absolute/cross.mk.conf \
    --host-prefix /absolute/native-prefix
```

A private MAKECONF selects the host prefix, then includes its configuration
through the exported `EMBERBSD-HOST-CONFIG.MK`. This preserves incoming target
flags across the host configuration for cross packages; native dependencies
(`USE_CROSS_COMPILE=no`) retain the host flags. Set
`EMBERBSD_HOST_MAKECONF` first only when using a separate bootstrap config.

```make
.if defined(BSD_PKG_MK)
# Select the native Ports prefix and its generated make mapping.
EMBERBSD_SDK_SOURCE=/absolute/EmberBSD-SDK
EMBERBSD_HOST_PREFIX=/absolute/native-ports-prefix
.include "/absolute/export/EMBERBSD-HOST-CONFIG.MK"
EMBERBSD_NATIVE_TOOLSET_MAKECONF=/absolute/host-tools.mk
EMBERBSD_CROSS_TOOLS=/absolute/new-cross-tools
EMBERBSD_CROSS_SYSROOT=/absolute/emberbsd-aarch64-sysroot
EMBERBSD_CROSS_HOST_PREFIX=/absolute/native-ports-prefix
EMBERBSD_CROSS_COMPILER_FAMILY=clang
# Host and target compiler families are separate selections.
EMBERBSD_HOST_COMPILER_FAMILY=clang
# Optional: amd64 rather than the AArch64 default.
EMBERBSD_CROSS_TARGET=amd64
# For the explicit GCC route only, set both matching tools and:
# EMBERBSD_CROSS_COMPILER_FAMILY=gcc
# EMBERBSD_GCC16_RUNTIME_PROVIDER=runtime
WRKOBJDIR=/absolute/work
DISTDIR=/absolute/distfiles
MAKE_JOBS=4
# Optional when these host tools are already installed:
TOOLS_PLATFORM.makeinfo=/absolute/host-texinfo/bin/makeinfo
EMBERBSD_BUILD_MSGFMT=/absolute/host-gettext/bin/msgfmt
EMBERBSD_BUILD_AUTOCONF=/absolute/host-autoconf/bin/autoconf
.include "/absolute/EmberBSD-Ports/profiles/common-build-tools/cross/mk.conf"
.endif
```

The profile selects native prefix `gsort` as one executable and exports C
collation for pkgsrc's `TOOLS_SORT`.
An `env LC_ALL=C sort` command loses its arguments in libtool PLIST expansion.
The prepared export carries the profile; the regression below checks the
selected prefix executable and its locale through actual pkgsrc targets.

Shell scripts selected by `REPLACE_SH` retain the target base `/bin/sh`.
The selected native `CONFIG_SHELL` and build commands remain unchanged.
The interpreter rewriter accepts the profile's existing replacement-variable
override; ordinary native packages keep their normal shell replacement.
`tests/target-shell-interpreter.py` checks all seven real staged bzip2 shell
commands and queries both cross and native policies. It requires the actual
bzip2 stage through `--stage`, plus `--pkgsrc`, `--makeconf` and `--host-prefix`.
The package interpreter checker still rejects host paths.

The cross profile defaults `CROSS_SYSCONFBASE` to `/etc` for base `rc.subr`
and `rc.conf`. `PKG_SYSCONFBASE` keeps pkgsrc's separate `${PREFIX}/etc` default.
Target builds put rc scripts in `/etc/rc.d`; native dependencies built with
`USE_CROSS_COMPILE=no` keep them under `${PREFIX}/etc/rc.d`. Explicit
`RCD_SCRIPTS_DIR` overrides remain supported.
The `../tests/cross-rcd-path.rb` check queries the actual D-Bus recipe and
runs pkgsrc's unmodified rc-script generator. It reproduces the wrong base
path and old service-directory path. It also checks three explicit overrides
and the native-prefix service directory:

```sh
BMAKE=/absolute/host/bin/bmake ruby ../tests/cross-rcd-path.rb \
  /absolute/pkgsrc/sysutils/dbus /absolute/cross.mk.conf /absolute/new-checks
```
pkgsrc defaults `PKG_RCD_SCRIPTS` to `NO`; installation does not start services.
See the [Xwayland lifecycle](../../../pkgsrc/wayland/xwayland/README.md#shared-socket-directories).

Package scripts substitute target `/usr/bin/sort` through `_CROSS_FILES_SUBST`.
The host wrapper path must never enter the installed scripts.
The regression runs the real helper and checks every library entry:

```sh
BMAKE=/absolute/host/bin/bmake ruby profiles/common-build-tools/tests/cross-sort.rb \
    /absolute/export/sysutils/attr /absolute/cross.mk.conf /absolute/new-results
```

After packaging attr, exercise its actual serialized installation helpers:

```sh
ruby profiles/common-build-tools/tests/cross-install-scripts.rb \
    /absolute/attr-2.6.0nb1.tgz /absolute/new-install-results
```

This check rejects host tool paths before execution. It unpacks the actual
`+INSTALL` script and runs directory/configuration helpers in a private prefix.
It checks creation, permissions, removal, and preservation of modified config.
It does not replace installation on the target system.

Use the host BSD make to build a target package, for example:

```sh
/absolute/host/bin/bmake -C /absolute/export/devel/pkgconf \
    MAKECONF=/absolute/cross.mk.conf package
```

Pkgsrc resolves native build dependencies separately from target runtime
packages. Add private paths for any required host tools through pkgsrc's tool
configuration. The EmberBSD target prefix remains `/usr/pkg`. Cross `install` populates
the private sysroot with package scripts disabled; actual `pkg_add` on the
target runs installation scripts, including Info registration.

Build-time C/C++ generators use the selected native Ports prefix and compiler
family; this host selection is independent from the target cross family.
Prepare its [make-variable include](native-toolset.md) before package metadata
or configuration. Missing selections and conflicting overrides stop the profile.
`NATIVE_CC` and `NATIVE_CXX` retain the selected native ABI arguments.
`CC_FOR_BUILD` and `CXX_FOR_BUILD` pass these commands to configure.
`HOST_CC` and `HOST_CXX` retain the selected executable paths with separate flags.
Target compiler flags, wrappers and sysroot settings remain separate.
The source fixtures do not establish an available native SDK bundle or package acceptance.

`python3 -B tests/cross-native-compilers.py --sdk-source SDK` takes a prepared pkgsrc tree,
cross MAKECONF and a new work path. Set `BMAKE` to the selected SDK `bmake`.
It checks every Bash `CC_FOR_BUILD` assignment and rejects all nine native
compiler/binutils aliases when they are replaced on the make command line.

`python3 -B tests/cross-native-routing.py --sdk-source SDK` takes a prepared pkgsrc tree, cross MAKECONF,
failed libX11 work directory, FreeType source directory and a new work path.
This Darwin/amd64 regression copies the actual cwrapper configuration into its private fixture and records
commands and results. It links and runs native C/C++, the upstream makekeys
source, and FreeType's unchanged native suffix probe under the polluted PATH.
It also checks libXt's final configure command and a target ELF link.
These checks do not establish full package or target runtime acceptance.

`python3 -B tests/cross-ncurses-native.py --sdk-source SDK` takes a prepared
pkgsrc tree, cross MAKECONF, ncurses work, the new profile and a new work path.
It rejects incomplete and system-tool selections before compiler probes.
The qualified Linux command must pass the unchanged upstream compile/run
probe under the recorded wrapper PATH and retain the AArch64 target link.
The ncurses work supplies the real cwrappers, configure probe and `confdefs.h`.
The old system compiler's target-linker failure is historical evidence.
A host-prefix driver can select its own absolute assembler and linker, so this
test does not require that old failure to recur.
All three runners require the selected SDK Python and `bmake`.
They use bounded SDK producer capture and retain typed failure results.
Their actual metadata, configure and compiler runs use the
[host prefix include](native-toolset.md). Source fixtures alone do not establish them.

The mDNSResponder version probe reads the target sysroot header during cross
builds and the host header during native dependency recursion.
The [mDNSResponder build contract](mdns-build-tools.md) selects Apple's current
2881.120.11 source and passes the target OS as a GNU Make argument. Its complete
NetBSD graph needs no lexer/parser generator. Darwin retains Flex and Bison.
Ordinary native/AArch64 GCC16 packages and 518 native public API cases pass,
including strict Memcheck. Installed DNS-SD and CUPS acceptance remain separate.
Host tool dependencies read the host bootstrap MAKECONF, so interpreter and
tool choices needed by those dependencies belong there as well.
`EMBERBSD_BUILD_MSGFMT` accepts an existing absolute GNU gettext-tools 1.0+
executable whose version command succeeds. It breaks the native
Python → xz → gettext-tools → Python bootstrap cycle without disabling NLS
or changing the selected libintl. Without this opt-in, pkgsrc's original
msgfmt dependency choice is retained. Put the setting in the host bootstrap
MAKECONF too, so recursively built host packages see it.
The same selection sets `GETTEXTDATADIR` to `<prefix>/share/gettext`. The
prefix is the logical directory named by the selected executable: a symlink
of the executable is not followed, and a symlink of that directory or its
parents stays in the selected path. The shell prints the whole path, including
spaces, so make does not apply `:H` to each word. `msgfmt` still appends its
compiled version suffix, so `share/gettext-1.0/its` supplies AppStream
metainfo rules after the prefix moves. The value is shell-quoted into the
configure, build, and global environments. An explicit `GETTEXTDATADIR` is
left unchanged. `devel/gettext-tools` does not use this tool while it is built.
Newly built gettext-tools pass `--enable-relocatable`. Upstream disables
rpath for that option and rewrites the Darwin install name with
`install_name_tool`. The native common-tools profile publishes the selected
`llvm-install-name-tool` under that name. Cross builds do not include it.
`build-aux/install-reloc` links each relocating wrapper from a fixed source
list. That list includes `progreloc.c` and has no `access.c`. When the target
gnulib `unistd.h` renames `access` to `rpl_access`, the wrapper compilation
defines `IN_RELOCWRAPPER` and `progreloc.c` calls the system `access`. The
library compilation leaves the rename in place, so `libgettextlib` still
provides `rpl_access`. On the unversioned NetBSD cross triplet, install-reloc
then stores each real program in program.bin and leaves the wrapper at the
public name. The tools PLIST records those 25 payloads with PLIST.relocbin.
Scripts installed with INSTALL_SCRIPT have no .bin sibling. Darwin and a
versioned NetBSD host do not stage program.bin, so those entries stay
commented out. The shared tools revision is 10. The Darwin native assignment
remains 9, because that host does not replace `access`, does not install
program.bin, and the later native revision line is unchanged.
The SQLite `readline` option is off by default on a Darwin build host.
This breaks the native Python → SQLite → editline → automake → help2man →
gettext-tools → Python bootstrap cycle. Target and native EmberBSD packages
keep the option on and use the base libedit.
`EMBERBSD_BUILD_CMAKE` similarly selects an installed CMake 4.4.4+ and matching
CPack alongside it. Use the native `devel/cmake` package from the host
bootstrap; the registered package alone satisfies the tool dependencies.
Both version commands must succeed, and all package `CMAKE_REQD` floors
still apply. The tools framework exposes the selected
pair through its normal wrappers. Keep this setting in the host MAKECONF
too. Clean a package's work directory after changing cached tool choices.

For cross builds, the common profile also sets CMake's target system,
processor and sysroot. Program lookup stays on the host. Header, library and
package lookup searches the pkgsrc buildlink root before the target sysroot.
This order retains the selected package when base has the same library name.
Base-only dependencies remain available through the sysroot. Native tool
dependency recursion receives none of these cross settings. This corrects
host-system detection even when the selected compiler already emits target
objects. The profile collects these settings in `EMBERBSD_CROSS_CMAKE_ARGS`;
the CMake configure framework appends them after the package Makefile, so a
recipe that assigns `CMAKE_CONFIGURE_ARGS=` (for example `math/lapack`) keeps
them. `tests/cmake-cross.rb EXPORTED_PKGSRC MAKECONF NEW_WORK` checks the
actual pkgsrc arguments and CMake identity/search behavior for AArch64 and
amd64, plus unchanged native recursion and the `math/blas` assigning recipe.
Its compiler-free fixture establishes configuration behavior; actual compiler and installed-consumer checks remain
separate. It also checks LLVM's final recipe arguments, so its local settings
cannot override the shared package-first order.

`tests/cmake-dependency-roots.rb EXPORTED_PKGSRC MAKECONF PREPARED_WRKOBJDIR NEW_WORK`
uses the real prepared protobuf buildlink stage, pkgsrc flags and environment.
Its GCC16 control finds base zlib 1.3.1 with the previous root order, then
the selected package's zlib 1.3.2 with buildlink first. Both API links pass.
Base `execinfo` fallback remains unchanged, as do native configuration and
provider hashes. This check configures and links; it does not execute target code.
Existing CMake build directories retain cached dependency paths. Reconfigure
them with the corrected profile and clear only the affected dependency cache
entries before the normal dependency rebuild and package checks.

`EMBERBSD_BUILD_AUTOCONF` selects an existing native Autoconf 2.73+ for plain
`USE_TOOLS+=autoconf` build dependencies. Its version command must succeed.
All `AUTOCONF_REQD` floors apply. The same directory must contain executable
`autoheader`, `autom4te`, `autoreconf`, `autoscan`, `autoupdate` and `ifnames`
with the same version. Invalid selections fail through `PKG_FAIL_REASON`.
The seven tools use normal pkgsrc wrappers without a redundant native package
dependency. This does not register an installed package or provide Automake.
Explicit 2.13/2.69 requests and `autoconf:run` or `autoconf:test` retain their
normal package dependencies and paths. A build-host path never substitutes
for those runtime or test providers. With no opt-in, the original choice stays.
Remove earlier `TOOLS_PATH`/`TOOLS_DEPENDS` overrides and put this setting in
the host MAKECONF too. Use a normally configured installation; relocation
environment variables that point at another Autoconf release must be removed.

Run the regression with a prepared export:

```sh
BMAKE=/absolute/host/bin/bmake python3.15 profiles/common-build-tools/tests/host-autoconf.py \
    /absolute/prepared-pkgsrc /absolute/native.mk.conf /absolute/cross.mk.conf \
    /absolute/autoconf-2.73/bin/autoconf /absolute/new-autoconf-results \
    --unpatched-autoconf /absolute/pinned-pkgsrc/mk/tools/autoconf.mk
```

The optional original Autoconf rules file must come from the same pinned
pkgsrc revision. Use it when the prepared input already carries this patch.
The test copies the real tool rules and consumer recipe. It checks native and
cross metadata, creates actual wrappers in private work directories, and
regenerates and executes a small configure/header contract. Bare `autoreconf`
with a restricted `PATH` fails at Libtoolize before the fix. It generates real
configure, Makefile and Libtool inputs after the fix. A missing-wrapper control
restores the failure. Exact native provider predicates are not duplicated.
Weak and strong existing predicates retain the required floor, including a
custom `LIBTOOL_REQD`. A prefix-only guard reproduces the lost floor. Target
compiler flags and target Libtool paths stay unchanged.

Default, legacy, runtime, test, no-autoreconf and no-Libtool routes retain their
metadata. Invalid paths, failed version commands, old versions, required-version
floors and missing or mismatched companions are rejected. These checks accept
host source generation. Target package and runtime acceptance remain separate.

The [Python recipe](../python.md) validates the matching host interpreter and
keeps installed extension metadata on the target side. SQLite and zstd
receive explicit target platform settings during cross compilation.
The [ICU runtime and SDK split](icu.md) keeps matching native generators on
the host. Cross runtime images contain shared libraries and user commands.
The exact SDK dependency retains `icu-config`, headers, generators and build
metadata in the host sysroot. The metadata regression remains
`tests/icu-cross-metadata.sh`; resource fixtures are now generated on the host.

Cross Ninja uses the matching native Ninja and Python to generate and build
for the target platform. Its normal native bootstrap is retained; the cross
build does not execute the newly linked target binary. The target package
declares its Python dependency for the installed browse tool.

## What the cross adaptation checks

Host dependency recursion drops cached target platform values and applies
the native common-tools profile, so host tools build with the host prefix
compiler instead of pkgsrc GCC or plain `cc`. Target package
metadata uses cross `readelf` and sysroot libraries, never the macOS loader.
It rejects missing ELF files, failed inspection tools and unresolved DSOs.
Scripts and empty files are not ELF providers. Relative, absolute and directory
symlink aliases resolve inside the target staging tree and sysroot; loops fail. Existing package-owned DSO
filtering and `CHECK_SHLIBS_SKIP` shell patterns remain supported.

### GCC 16.2 cross-runtime checks

The GCC-specific compiler wrappers preserve the selected GCC16 CRT and runtime paths even
when Libtool reconstructs its link command. They also add the sysroot
`/usr/lib` as a link search path. GNU ld needs it to resolve base libraries,
such as `libm.so.0`, that package libraries require. The profile rejects a
sysroot whose GCC16 C++ headers do not define `_GLIBCXX_HAVE_TLS`. Packages retain normal pkgsrc
file, permission, RPATH and shared-library checks, and record root/wheel
ownership rather than the Mac user's UID.

For Info manuals, cross package scripts use the target base
`/usr/bin/install-info` when it is present. If the base sysroot omits it,
pkgsrc adds `pkgtools/pkg_install-info` as a target runtime dependency and
records `/usr/pkg/bin/pkg_install-info` for the target. The build wrapper is a
no-op in both cases. A Perl runtime tool is allowed only when the target Perl
package is staged at `/usr/pkg/bin/perl`. Pkgsrc retains Perl as a target
runtime dependency and writes the target path into Perl script shebangs.
The interpreter check accepts the target base `/bin/sh`. The packages-only
sysroot does not contain it; other interpreters stay checked.
Bash runtime scripts use the target `/usr/pkg/bin/bash`. A `bash:run` tool or
a `REPLACE_BASH` list makes the target Bash package a run dependency. The
dependency also applies when the target Bash is not staged yet: pkgsrc
installs it first, and bulk builds order `shells/bash` before its consumers.
It remains a runtime dependency even when the host platform supplies Bash.
Build generators and tool wrappers retain host Bash; `REPLACE_BASH` records
the target interpreter for installed scripts. Other
unsupported `:run` tools still fail explicitly. Libtool declares GNU M4 as a
target package dependency.

## Acceptance

Run `tests/cross-pkgsrc.sh` against a staged pkgconf package. It exercises real
pkgsrc parsing, native dependency recursion, ELF metadata and failure cases.
`tests/native-recursion-compiler.sh EXPORTED_PKGSRC CROSS_MAKECONF NEW_WORK`
recurses from `math/py-numpy` into `devel/py-meson_python` as a native tool
dependency. It requires the host prefix compiler and no GCC16 dependency, and
checks that `math/blas` keeps the cross compiler.
`tests/native-recursion-fortran.sh EXPORTED_PKGSRC CROSS_MAKECONF NEW_WORK`
evaluates `math/blas` as native recursion of the Clang profile. Native Fortran
uses the host Flang with the native prefix Flang-RT and no pkgsrc Fortran
module. Without that Flang-RT the recipe refuses with a reason; it never falls
back to GCC.
The Clang family skips every `lang/gcc16*` package (`PKG_SKIP_REASON`).
`scripts/cross-bulk.sh order` records skipped list entries in `STATE/skipped`
and refuses a graph in which any package reaches a skipped one, so a Clang
bulk never orders a GCC16 compiler or runtime.
Independent dependency queries in each order frontier run up to
`CROSS_BULK_JOBS` at once (default: CPUs available to the selected SDK
process); the graph files are merged in sorted order. The pkgsrc build-options
cache is separated by target and native node role because both roles can
contain the same `PKGBASE`.
An unchanged order reuses its saved graph when the shared cache identity,
exact roots, installed package metadata and build-option snapshot still match.
The graph records each distinct makefile and parent directory from
`.MAKE.MAKEFILES` once. The next run checks these paths in batches.
New `hacks.mk` files, changed or removed includes and changed roots
invalidate the graph.
The path normalizer gives `profiles/<name>` its own `@MAKECONF_PROFILE@`
token when `cross/mk.conf` has a sibling parent `mk.conf`. This token remains
distinct from `@MAKECONF_DIR@` for files beside the selected cross makefile.
For a fingerprinted export, the controller selects the SDK Python once and
passes that path to dependency workers. Each worker still verifies the held
export lock before querying package metadata.

After switching the last profile that used an old export, set
`CROSS_BULK_RETIRE_STAGE` for one `build` or `selected-build` invocation.
Use the absolute path of the old fingerprint directory. The controller
passes it to [stage retirement](../../../README.md#package-integration)
after a successful build and writes the cleanup report to standard error.
The option stays out of workers and package cache keys.
The controller requires a fingerprinted `PKGSRCDIR` for this option.
Cancellation before cleanup keeps the previous stage. Once removal
starts, follow the recovery steps in the stage retirement instructions.

`scripts/tests/cross-bulk-gcc16-guard.sh PKGPATH NEW_OUTPUT` checks both with
a list that names the GCC16 recipes and with an injected GCC16 dependency.
The GCC16 recipes themselves skip under the Clang family and do not ask
for their `GCC16_*` build-host inputs there. Fetch and build check
`PKG_SKIP_REASON` again, so an order written by an older tree cannot fetch
or build a GCC16 package; it is recorded in `STATE/skipped` and its
dependents are blocked. The guard scans the compiler, dependency and flag
variables of PKGPATH for GCC16 references. `cross-bulk-parallel.sh` uses
a recording bmake and private package databases to test how fetch and build
handle a skipped package in a stale order.
`scripts/tests/cross-bulk-options-cache.sh NEW_OUTPUT` checks that
a serial order queries each dependency once per role and produces the same
graph as an uncached order. `scripts/tests/cross-bulk-graph-cache.sh
NEW_OUTPUT` checks graph reuse and invalidation for added `hacks.mk`, changed
and removed external includes, and root changes. Parallel workers can both query a cold entry
before either writes it. With the same MAKECONF, fetch completes without a
new option query. After MAKECONF changes, both consumers query the shared
dependency during the skip check and again during fetch.

`/opt/emberbsd/bin/python3.15 -B scripts/tests/test_cross_build_paths.py`
checks path token boundaries. `scripts/tests/native-profile-makefiles.py
BMAKE NEW_WORK` checks the real cross profile through its native branch with
SDK bmake. It confirms `.MAKE.MAKEFILES` reports parent inputs and compares
the recipe digest across two checkout roots. `scripts/tests/pre-push.sh`
runs this regression.
It is a fixture: a recording bmake on a small tree of two roots with one
shared uninstalled dependency stands in for pkgsrc, so the result does not
depend on what the real sysroot has installed.
The build resolves its logical-CPU capacity through the selected SDK;
`CROSS_BULK_CPUS=N` passes an explicit capacity to that resolver. It runs
`CROSS_BULK_JOBS` packages at once, by default half the selected CPU capacity.
A package starts when every target dependency in `STATE/edges` is done; a
failed, blocked or skipped dependency blocks it; the deepest dependency
chains start first. All running packages share one GNU make jobserver FIFO
with one token per CPU: GNU make and Ninja builds take tokens while they have
work, so the packages still compiling use the CPUs that others leave idle.
BSD make, an explicit `-j`, `MAKE_JOBS.<PKGPATH>` and `MAKE_JOBS_SAFE=no`
take their tokens when they start. Tools outside the jobserver get
`MAKE_JOBS`, the CPU capacity divided by `CROSS_BULK_JOBS`. Every link holds
a host link slot (SDK `docs/link-launcher.md`). Explicit `CROSS_BULK_JOBS`
cannot exceed capacity. Order
writes the native tools as graph nodes `PKGPATH@native`: `TOOL_DEPENDS` and
`BOOTSTRAP_DEPENDS` of a target package, and every dependency of a native
node. Planning completes the target closure before querying native nodes, so
native tools needed by target packages receive the same `CROSSTARGETSETTINGS`
as fetch and build. Native-only tools keep their native context. A native node
is a job of its own, built with `USE_CROSS_COMPILE=no` and done once the native
package database has one matching name at the tree's version or newer
(`pkg_info -e 'BASE>=VERSION'`) and that installed name satisfies every
incoming dependency pattern. A current native package retains its runtime
dependencies and omits its own build tools. A later exact constraint that
rejects the selected name restores those build edges. This keeps the
bootstrap tools that need each other (coreutils, gettext-tools, python) out
of the graph. When two native nodes to build need each other (a revision
bump of both coreutils and perl), order breaks the cycle at the first sorted
edge whose dependency pattern the native database already satisfies: pkgsrc
builds that dependent with the installed package. Order reports each such
edge as `Cycle broken: DEPENDENT builds with the installed DEPENDENCY` and
refuses any other cycle;
`scripts/tests/cross-bulk-native-cycle.sh NEW_OUTPUT` checks both.
An older installed package is not current: its node is built
again and replaces it with the pkgsrc `replace` target (`pkg_add -U`), which
keeps the packages that depend on it registered. A newer host clang stays
current when all incoming constraints allow it. Before installing a native
recipe into the prefix, cross-bulk checks its name against the ordered
graph with `pkg_admin pmatch`. During a downgrade `pkg_add -U`
also checks every registered reverse dependency, including packages outside
the order. If an exact dependency would break, the old tool stays installed
and the package log names the dependent. Run `order` first for a saved graph
that predates native dependency patterns.
`scripts/export-build-graph.py --host-current` uses this same `pkg_info -e`
rule for a publication graph: a current host node keeps only `DEPENDS`.
It does not apply the `sort_edges` ordering cut, and a target cycle is unchanged.
`scripts/tests/cross-bulk-native-version.sh NEW_OUTPUT` checks this. Before
replacing a native package, cross-bulk uses the SDK's package update check
with the selected native `pkg_admin` and the exact old package and new archive.
That check proves that removed versioned libraries retain a compatible loader
identity. If ABI proof does not apply, the same API scans each installed
dependent's ELF and Mach-O images. A removed load, missing file, unreadable
metadata, or no inspectable image keeps the package in `PACKAGES-native/All`
for an install with its dependents. Later `pkg_add` checks registered
dependency patterns. The regression
`scripts/tests/cross-bulk-native-replace-check.py SDK_SOURCE HOST_PREFIX NEW_OUTPUT`
checks a compatible replacement and a loaded library removal through the
normal SDK update API. `scripts/tests/cross-bulk-native-replace-libraries.sh SDK_SOURCE HOST_PREFIX NEW_OUTPUT`
checks the guard through a full cross-bulk build. A native package built before the native profile kept rc.d scripts in
the host prefix recorded `/etc/rc.d` in its `+DIRS`; its `pkg_add -U`
removal ran `rmdir -p /etc/rc.d`, which on macOS waits on a privacy prompt
with the database lock held. Before each install into the native database,
the build's `pkg_add` wrapper therefore marks each refcounted directory or
file outside the recording package's `@cwd` prefix as `+PREEXISTING`, so
pkgsrc's `+DIRS` and `+FILES` removal leaves it alone; the log names each
marked path. `scripts/tests/cross-bulk-native-outside-dirs.sh NEW_OUTPUT`
checks this. A fresh `cross-bulk.sh order LIST STATE` includes the complete target
and native dependency graph. Regenerate it only when dependency selection
changes; a build resumes from its saved order and done records. Order refuses
a graph with a cycle or unreadable dependency query; a failed query keeps the
previous order, edges, skipped list and done records. The order sorts with
`tsort` from the selected PATH; without it, order, selected-order and
selected-build stop before the first query
(`scripts/tests/cross-bulk-order-tsort.sh NEW_OUTPUT`). Nothing is locked while
a package compiles: the build passes a `pkg_add` wrapper as `NATIVE_PKG_ADD_CMD`,
which runs `pkg_add` as the SDK writer of the package database it installs
into (`scripts/prefix-lock.py` of the SDK). Installs into one prefix never
overlap, and installs into the target sysroot and the native prefix run
independently. The supervised stage reads both prefixes until it stops. An
install of another build into such a prefix stops before it changes a file
and exits with 75; build in a separate prefix or wait for the other build.
Only the
active controller writes the state lists. SIGTERM starts no new package, lets the
running ones finish and exits with 143; the next run skips the done packages.
For an existing stage whose installed dependency has added buildlink files,
`CROSS_BULK_BUILDLINK_PROVIDER=NAME cross-bulk.sh buildlink-refresh PKGPATH[@native] STATE`
uses the normal provider factory under the stage lock. It checks package inventory,
existing links and collisions, preserves compatible objects and retries interrupted
link updates. The link plan uses the destination filesystem and its filename
case rules. Provider metadata comes from the installed package database.
Retained phase caches can still name the replaced package revision.
Existing libtool `.la` outputs must exactly match the current factory
output after relocating only its temporary buildlink root; new or changed `.la`
outputs are unsupported and cause refusal. The live factory does not rewrite them.

For a package whose stage already exists, `cross-bulk.sh package-install PKGPATH STATE`
runs that package's normal `package-install` target, or
`package` plus `replace` when the target sysroot already has its package
base. It holds `STATE/build.lock`, does not clean the `WRKDIR`, and updates
only that package's state rows: success records the package and clears its
failure/block entries; failure records the failure and keeps prior successes.
`cross-bulk.sh package PKGPATH[@native] STATE` uses the same stage-local
checks and lock but creates package archives only, refusing unpreflighted
missing dependencies. Success goes to `STATE/packaged`, failure to
`STATE/package-failed`; installed-state rows are unchanged. Matching paired
Qt roles are packaged from their retained full stage, which remains reusable.
Neither package is installed. When the saved pkgsrc tools cookie differs from
current `USE_TOOLS`, the stage-local package path refreshes the affected tool
wrappers through the pkgsrc factory and reconfigures the retained stage. Only
additive changes are supported. It
preserves unchanged wrappers and compatible objects; custom `post-tools` is
not supported for this refresh.
For an existing stage whose archive and earlier patches still match the installed
package provenance, `cross-bulk.sh patch-refresh PKGPATH[@native] STATE` replays
the old and current ordered patch series and atomically updates only changed
source files. It preserves compatible objects and unchanged file times, then
invalidates the build stage. The command refuses incompatible provenance,
custom patch hooks, and unsupported substitutions affecting changed source files.
For an existing changed patch, set `CROSS_BULK_PATCH_REFRESH_PREVIOUS_RECIPE`
to an absolute directory containing the installed recipe's Makefile, distinfo,
patches, and recipe-local includes. The installed package provenance binds those
inputs; the current recipe is reconfigured before the next build. Current local
includes may change configuration or package policy when source preparation,
extraction hooks and substitutions remain identical. Both recipes' local inputs
must stay unchanged during replay. When one unchanged substitution at
`pre-configure` or `do-configure-pre-hook` affects the changed files, also set
`CROSS_BULK_PATCH_REFRESH_EXISTING_SUBST` to its class name. The owner replays
that class against both candidates and retains the verified existing cookie.
If an older patch inventory omits patches from that installed recipe, each
omitted patch target must already match the complete old replay. These files
are verified within the same transaction and retain their timestamps; an
unapplied or divergent omitted patch is rejected. Archives may contain verified
internal symlinks, but patch targets and backup paths must not traverse them.
Extraction remains bounded to 512 MiB per candidate.
Unsupported changes and mismatched live inputs remain errors.
Normal builds and stage-local commands lock each selected work directory until
their owned worker session has drained.
An archive by itself is not treated as a completed build. The single package
uses the selected SDK's full CPU budget for `MAKE_JOBS`. On TERM/INT/HUP it finishes
the active package before releasing the lock.
`scripts/tests/cross-bulk-native-tools.sh NEW_OUTPUT` checks all four
dependency classes, transitive native tools, installed native leaves,
cycles, and package scheduling with a recording bmake.
`scripts/tests/cross-bulk-order-unreadable.sh NEW_OUTPUT` checks refusal and
state preservation on an unreadable dependency.
Set `CROSS_BULK_TEST_HOST_PYTHON` and `CROSS_BULK_TEST_SDK_SOURCE` to the
selected SDK Python and checkout. Set `TEST_PYTHON` and `TEST_SHELL` for
fixtures that request them. Fixtures that use `scripts/tests/lib/bmake-proxy.sh`
set `CROSS_BULK_TEST_REAL_BMAKE` to their own bmake command.

Fixtures that take a `PKGPATH` use the supplied `BMAKE`, `MAKECONF` and
`PKGSRCDIR`. Give the test its own work, distfiles, packages and package
databases. Use a disposable sysroot for operations that change target files.
`NEW_OUTPUT` holds the test state. `MAKECONF` selects the paths pkgsrc uses.

`scripts/tests/cross-bulk-parallel.sh NEW_OUTPUT` checks scheduling, the shared
jobserver and database-install serialization on a small graph.
Removing an old work directory is not on a package's path either: before a
package builds, the build renames its old `WRKDIR` into
`WRKOBJDIR/.cross-bulk-trash`, one rename on the same file system, so the
path is free at once and the clean step has nothing left to remove. One
background deleter per build removes the trash, one tree at a time with
`nice -n 19` and the host background I/O policy (`taskpolicy -b` on macOS,
`ionice -c 3` where present), never follows a symbolic link out of it and
stops with the build. A build that runs to its end then empties the trash
before it returns, so the workdirs of its last packages do not stay on disk;
the next build removes what a stopped or crashed run left. Without a `WRKOBJDIR` or for a
`WRKDIR` on another file system, the clean step removes the old `WRKDIR` as before.
A package whose `WRKDIR` went to the trash gets no clean step: every
target-mode bmake run parses the package again, which takes seconds.
A successful package's workdir is retired once its archive is written and its
install or replace succeeded: object files are not kept after the package
exists, which is what filled build disks before. The deleter removes it in the
background, or the same scoped pkgsrc `clean` target is used when it cannot be
moved to trash. Failed and reused packages are left alone, so a failure can
still be diagnosed and retried. A cleanup failure warns without changing the
package result. `scripts/tests/cross-bulk-clean-success.sh NEW_OUTPUT` checks
the retired workdir, the empty trash at the end of a build and the kept failed
workdir.
When a package set contains both roles of a supported split package,
`cross-bulk.sh` compares their expanded source, toolchain, option, and compile
settings and shares the compiled stage only when they match. This currently
covers LLVM runtime/SDK, Qtbase runtime/devel and ICU runtime/devel.
Set `CROSS_BULK_SHARED_BUILD=no` to request independent builds. A verified
source producer with a compatible retained build can restore its full
install stage. Missing build evidence or differing compile inputs select
independent consumer packaging. The producer workdir is retired only
after the consumer package succeeds. `scripts/tests/cross-bulk-llvm-shared-stage.sh`
checks all three pairs, including stage cleanup, source reuse, independent
packaging, stage-local recovery and failure retention.
For the same reason each target package gets one `package-install` run,
which does the depends, package and install steps. When the sysroot already
has another version of the package (pkg_info -e PKGBASE), for example one
from an earlier pass before a `PKGREVISION` bump, `pkg_add` would refuse to
install over it, so the build runs `package` and then the pkgsrc `replace`
target (`pkg_add -U`), which keeps its dependents registered.
`scripts/tests/cross-bulk-target-replace.sh NEW_OUTPUT` checks this.
A replace, native or target, deletes the files of the installed package
before it adds the new ones, so a build that uses that prefix or sysroot
at the time can miss them (a compiler wrapper linked with the native libffi
fails with "Library not loaded" while libffi is replaced). The job therefore
builds its package, writes `RUN/KEY.replace` and waits; the scheduler starts
no job while one waits, and when every running job waits it renames one
request to `RUN/KEY.replacing`, which runs the replace alone.
`scripts/tests/cross-bulk-exclusive-replace.sh NEW_OUTPUT` checks this.
Every pass checks each done package by its `PKGNAME`. The build keeps the
show-vars answers in `STATE/vars` together with the makefiles that parse read
(`.MAKE.MAKEFILES`). It records the device, inode, size, modification time
and status change time of each file and directory. It parses the package
again when these values change. Possible causes include
a `PKGREVISION` in an included `.mk`, an edited MAKECONF, a replaced tree or a
new file such as `hacks.mk` next to a makefile. This holds for a Git checkout
and for an exported or hand-edited tree alike. `CROSS_BULK_VARS_CACHE=no`
turns the cache off.
Before it takes stage locks, the controller queries independent package directories
in parallel. It uses the SDK CPU budget or the explicit `CROSS_BULK_JOBS` limit.
It sends the complete lock list to the supervisor in package order.
`scripts/tests/cross-bulk-trash.sh NEW_OUTPUT` checks with a slow clean step
that no package waits for a removal.
`scripts/tests/cross-bulk-clean-success-fallback.sh NEW_OUTPUT` checks native
fallback settings and preservation of failed workdirs.
`scripts/tests/cross-bulk-fetch-present.sh NEW_OUTPUT PKGPATH` checks that
fetch skips a package only when DISTDIR has each distinfo file at its
recorded size. The build still verifies the checksums.
`tests/cross-tools.py` explicitly selects the GCC profile and checks GCC tool
composition, refusal of existing output,
missing host tools, target Info utility routing and the pkgsrc runtime
dependency. It does not execute target binaries on the host.
`tests/cross-runtime-perl.py` checks staged target Perl dependency and shebang
selection, refusal when Perl is absent and the platform has no stored Perl
config.sh, and unchanged native behavior.
`tests/cross-perl-run-unstaged.py` checks that six real `perl:run` recipes are
accepted before the target Perl is staged when the platform has a stored Perl
config.sh, with a target `PERL5` and a host build Perl, and refused without it.
`tests/cross-runtime-bash.py` uses the real OCCT recipe. It reproduces the
unpatched refusal, checks target runtime and host generator dependencies,
executes a host generator, and runs the real interpreter replacement target.
It also checks unchanged native selection and the run dependency when the
target Bash is not staged, also with a host platform Bash. The real
`textproc/cwdiff` recipe uses `REPLACE_BASH` without `bash:run`; it must get
the target interpreter and the target Bash run dependency. These checks do not run target Bash;
installed target execution and package lifecycle acceptance remain separate.
`tests/cross-recipe-targets.py` queries the real chrony and Aravis recipes
with bmake. A cross chrony configure must name the target system, release
and machine. Cross Aravis must give Meson the build host `glib-mkenums` and
`glib-compile-resources`. Native builds must keep both recipes unchanged.
On a macOS host the native queries select Darwin, so they do not cover a
native NetBSD build.
`python3 -B tests/prepare-tools-target.py --sdk-source SDK NEW_WORK` runs the real
helper with fake amd64 tools. It needs no compiler or pkgsrc export. It checks the
imports, every composed link, a wrong compiler and existing output.
`tests/prepare-tools-clang.py` exercises the default Clang route with the selected
host-prefix Python and Clang. It reuses the SDK producer fixture to make a
synthetic completed sysroot, then compiles assembly and links relocatable ELF
objects for AArch64 and amd64 through the prepared assembler and linker routes.
That fixture validates command composition only; it is not target-runtime or
ABI acceptance. The test also checks missing/mismatched sysroot refusals and
queries real pkgsrc package metadata with bmake. Supply the `pkgsrc` tree of a stage made by
`scripts/pkgsrc-export-stage.py prepare` so the `cross.NetBSD.mk` overlay is applied, together
with the selected host prefix. The test creates a private synthetic OS TOOLDIR
inside `NEW_WORK` and does not write into an installed OS TOOLDIR:

```
python3.15 -B profiles/common-build-tools/tests/prepare-tools-clang.py \
  --sdk-source SDK --host-prefix HOST_PREFIX \
  --pkgsrc PKGSRC_EXPORT --bmake HOST_PREFIX/bin/bmake NEW_WORK
```

The existing fake GCC composition and cross-profile tests pass
`--compiler-family gcc` explicitly. Cross profile metadata selects GCC only
with `EMBERBSD_CROSS_COMPILER_FAMILY=gcc`; Clang is the default.
In this helper, the GCC16 `host.py` resolves `sdk_source` to the LLVM module.
That module therefore defines the same `PRODUCER_QUARANTINE`; the test compares both values.
`python3 -B tests/cross-targets.py --sdk-source SDK BMAKE NATIVE_INPUTS_MK`
checks both target tool compositions,
real make variable expansion, runtime-provider selection and mixed-target rejection.
`NATIVE_INPUTS_MK` must set the host prefix and make mapping documented in
[native-toolset.md](native-toolset.md). It must not replace the synthetic target
compiler or sysroot inputs. The test retains the target/TLS checks and rejects
native role aliases, reserved variables and ABI flag overrides.
Run this real make check with an installed native Ports prefix.
`tests/cross-libc.rb BMAKE NEW_WORK` exercises the actual pre-extract guard:
canonical aliases pass; four missing and four divergent libc paths fail.
That guard detects inconsistent copies, not the origin of an otherwise
consistent sysroot. See [the separate provenance requirement](sysroot.md).
`tests/host-msgfmt.sh` checks the opt-in on native/cross pkgsrc configurations,
preserved defaults and libintl, rejection of invalid tools and a real
translated plural/context catalog consumer on the Mac host.
`tests/host-cmake.sh` checks the native/cross selection, preserved defaults,
version and companion-tool guards, and a compiled/installed host C/C++ consumer.
The [Go discovery repair](gettext-go-detection.md) rejects unrelated programs
named `go` and preserves compiler preference and explicit overrides.
`tests/host-gettext-xml.sh` checks installed XML translation after the direct
libxml2 link repair in gettext-tools 1.0nb1. Maintained and generated makefiles
carry the same change; the macOS host package retains its XML functionality.
`tests/ninja-cross.sh` checks native/target command separation and pkgsrc's
parallel-build limit, including an unset job count and `MAKE_JOBS_SAFE=no`.
Ninja declares `od` for its upstream `src/inline.sh` data generator. The tool
comes through pkgsrc's selected provider; no system path is embedded in the
recipe. `tests/ninja-inline.py` queries the real exported recipe and runs the
unchanged script with selected `od`, `sed` and `printf`, checking exact bytes and the
missing-`od` failure. Native package installation is a separate check.
The native Python bootstrap forwards the selected job count through
`--bootstrap-jobs` to its final self-rebuild, including pkgsrc serialization.
Omitting that upstream extension retains Ninja's original default. The
`tests/ninja-bootstrap-jobs.py` check executes the actual option parser and
final child invocation with a recording subprocess, and queries the real
native recipe's normal and serialized commands; it runs no compiler.
`tests/cross-generators.sh` checks native/cross Libtool auxiliary selection
and executes C/C++ generators through the real configure environment. It
also rejects missing compiler exports and invalid compiler paths.
The separate `tests/pkg-add-sysroot.sh` compares original and repaired host
package tools. It checks replacement, same-version reinstall, shared-directory
ownership, partial-extraction rollback and native behavior.
`tests/pkg-deinstall-sysroot.py PKGTOOLS_SBIN NEW_WORK --bmake BMAKE`
runs the actual cross deinstall make rule with isolated data packages.
The rule passes a logical database and prefix separately from DESTDIR.
The regression reproduces stale ownership with the original rule, then checks
payload, package records, ownership keys and replacement with the repair.
It also checks unchanged native flags and dependency protection. Use the
patched native package tools described above; no force flags are used.
The separate `tests/pkg-admin-destdir.sh ORIGINAL_PKG_ADMIN FIXED_PKG_ADMIN NEW_WORK`
checks `pkg_admin rebuild` and `add` against a staged tree. It verifies that
file checks use DESTDIR while B-tree keys retain target paths.
`tests/pkg-admin-check-stage.py --pkg-admin PKG_ADMIN --work-dir WORK`
checks `pkg_admin -P ... check` through staged absolute and relative symlinks,
including directory links, checksum failures, loops and host-only targets.
The cross package tools also carry the OS replacement dry-run repair from
EmberBSD `c22fa34ebe0`. A successful simulated deletion returns zero. Real
deletion results and metadata errors retain their original return values.
Run `python3 -B tests/pkg-add-dryrun.py --sdk-source SDK --source PERFORM_C
--work NEW_WORK` from this profile to check both complete source functions.
The fixture adapts the OS contract for alternate-root script selection.
It checks 69 cases, including all `Fake`, `Destdir` and `NoInstall` combinations.
Use `--extract-only` for separate target compilation and analysis. Use
`--compiler` and repeated `--cflag=FLAG` options for native memory checks.
The test uses private metadata directories. It launches no package tools.
A passing source fixture does not qualify an installed package transaction.

These scripts print their required positional arguments when called without
arguments. Set `BMAKE` to the host bootstrap BSD make.

Target acceptance scripts in this directory require a new output directory:

- `run-pkgconf-tests.sh`: upstream API binaries and CLI fixtures, plus an
  installed C API consumer built with the selected GCC16.
- `run-m4-tests.sh`: upstream manual examples, stack-overflow test and Info
  registration through the installed package.
- `run-libtool-tests.sh`: C11/C++20 shared and static consumers, exceptions,
  actual runtime linkage, libtoolize, shlibtool and uninstall.
- `run-binutils-tests.sh`: GNU assembler/linker and archive consumers,
  DWARF5/64, split debug information, stripping, C++ DSO exceptions,
  GNU CTF and unresolved-symbol errors; see [Binutils](../binutils.md).
- `run-python-tests.sh`: installed C/C++ consumers, extension loading,
  build-details agreement and focused upstream Python suites.
- `run-meson-tests.sh`: installed Meson/Ninja with Python314, explicit GCC16
  and Binutils 2.47; C/C++ shared/static libraries, Python embedding,
  incremental builds, error propagation, browse interpreter and installed RPATH.

The Meson check retains `werror=true`. Base ld 2.42 emits compatibility
warnings for unused libc/libm symbols and fails the shared-library link;
installed GNU ld 2.47 passes the same object and flags. The test selects
current GNU as/ld through GCC specs; GCC's bootstrap defaults and collect2/LTO
remain separate migration gates. The upstream `unittests.internaltests`
group also runs in the VM with Python314; see [the validation record](validation.md).

Pkgconf builds its test binaries as upstream `noinst_PROGRAMS` during `all`.
Copy the actual `WRKSRC/.libs/test-api-*` and `.libs/test-runner` ELF files;
the similarly named files in WRKSRC itself are host Libtool shell wrappers.
Copy pristine upstream `tests/` and `t/` directories separately from those
cross-built binaries. For GNU M4, transfer upstream `checks/` and `examples/`.
On macOS, create transfer archives with
`COPYFILE_DISABLE=1 tar --no-xattrs --exclude '._*' ...`; AppleDouble files
otherwise become unintended test inputs on NetBSD. Do not count a host
execution or version string as target acceptance. The [Libtool record](../libtool.md)
explains source regeneration and target script conversion.

## Shared build directories

Install a new Darwin SDK at `/opt/emberbsd`. Keep its native tools separate
from the target sysroot. The SDK checkout, application sources and writable
build tree can use different absolute paths on every host. Select the same
prepared toolchain, compatible sysroot and Make options for all applications
of one ABI. The SDK and Ports use the following defaults.

| Data | Default |
| --- | --- |
| User cache | `EMBERBSD_CACHE_ROOT=$EMBERBSD_CROSS_HOST_PREFIX/var/cache` |
| Shared recipe export | `$EMBERBSD_CACHE_ROOT/pkgsrc-export/FINGERPRINT/pkgsrc` |
| Source archives | `$EMBERBSD_CACHE_ROOT/distfiles` |
| Object cache | `$EMBERBSD_CACHE_ROOT/ccache` |
| Build root | `EMBERBSD_BUILD_ROOT=$EMBERBSD_CACHE_ROOT/build` |
| Target work and packages | `$EMBERBSD_BUILD_ROOT/target/TARGET/OS_VERSION/COMPILER-LIBC/{obj,packages}` |
| Native work and packages | `$EMBERBSD_BUILD_ROOT/native/OS/ARCH/COMPILER/{obj,packages}` |

Set the cache root in the environment to select another volume. An explicit
`WRKOBJDIR`, `DISTDIR` or `PACKAGES` takes precedence. Use separate roots
lists and state directories for projects.
Keep the shared archives and compiler cache. Do not copy mutable CMake or
Ninja state between hosts. A changed toolchain requires new prepared commands.

### Shared object and package output locks

The stage supervisor uses the SDK's `ContextLocks` for selected object and
package roots. It reads `WRKOBJDIR` from the existing stage plan. Target
nodes use `PACKAGES`. Native nodes use the separate native package directory.
An empty `WRKOBJDIR` selects the parent of the recipe's work directory.

The supervisor resolves symbolic links and holds the locks until all workers
exit. A second build with a different `STATE` that needs either root waits
before writing packages. A signal cancels the wait before the build starts.
Keep the lock files in place. The SDK reuses them on the next run.

Workers in the same build run in parallel. Builds that share an output root
run in sequence. Separate output roots can run at the same time. Output locks
do not remove the package database reader lock: an active reader still blocks
a writer to that package database. Use local storage with advisory file locks.
See [concurrent builds](../../../docs/concurrent-builds.md) for lock order
and the shared CPU budget. Check contention with the selected SDK tools.

```sh
"$HOST_PYTHON" -IBS scripts/tests/cross-bulk-shared-output-lock.py \
    --bmake "$BMAKE" --host-python "$HOST_PYTHON" --sdk-source "$SDK"
```

## ccache

Every Clang cross build uses `ccache` from the native prefix. The default
limit is 20 GB across targets. Run the documented `prepare-tools.py` command
once to refresh bindings made before the compiler identity was introduced.
This operation writes new commands without rebuilding LLVM or the sysroot.
It records a SHA256 of the verified compiler binaries, target and normalized
command arguments in `target.mk`. The compiler check and namespace use that
identity. Moving a wrapper has no effect on it. This avoids the per-query
scan of the LLVM package database and checksum of the command file.

`CCACHE_BASEDIR` makes source paths relative to the object root. Compiler
prefix maps remove host work and sysroot paths from debug information and
`__FILE__`. A metadata query with `EMBERBSD_KEY_QUERY=yes` omits the cache
launcher and storage settings. The cross compiler still sees the same flags.
Use the following test with the SDK Python and bmake. Add
`--bindings FIRST SECOND` for two separately prepared Clang tool directories
that select the same target and sysroot. The test compares the cached object
to a cold compilation in the second tree and checks the hit count.

```sh
"$sdk/bin/python3.15" -B profiles/common-build-tools/tests/cross-ccache.py \
    --bmake "$sdk/bin/bmake" --work-parent "$work"
```

## Reuse key

A package is built again only when its reuse key changed. The key has three
parts: the recipe digest, the interfaces of the resolved providers (below) and
the target ABI (`MACHINE_ARCH`, `OPSYS`, `OS_VERSION`, the cross target and
the C++ runtime ABI namespace of a native Darwin build,
`EMBERBSD_NATIVE_CXX_ABI_NAMESPACE`; evaluated variables of the digest). A
target ABI field without a value selects nothing and is not written into the
digest, so a new field keeps the keys of the builds that do not use it. This
section is the one list of its inputs.

Before a package builds, `scripts/cross-bulk-inputs.py` makes its recipe
digest from one bmake query with `EMBERBSD_KEY_QUERY=yes`:

- the evaluated values of the build-relevant variables named in
  `build_input_names` of `scripts/cross-bulk.sh` (package name and path,
  distfiles, patches, options, languages and tools, configure, CMake and Meson
  arguments, make and install environment, targets and directories, compiler
  flags and programs, dependency patterns, the cross context and the native
  toolset selection), and the build options of each dependency;
- the Make statements in the recipe, selected includes and configuration.
  Ignore Make comments, blank lines and job count controls. Preserve
  commands, conditions, escaped data, effective flags and unknown paths.
- the remaining recipe files, distinfo, patches and local files by content.
- the prepared target compiler identity and the other selected tools by
  command, content and version.

The selected host LLVM tool identities are part of this digest. A host LLVM
change invalidates package objects that use those tools.

The digest represents known storage roots by their roles. Keep target
runtime paths, the package name, including its revision, and ABI inputs.
A new library version builds a new library. Compare the provider interface
before rebuilding a consumer. A change to a tool that runs on the build host
can change its output even if its shared library ABI stays the same.

Cross-bulk tries an installed SDK selection, then the local archive and its
key. On the first local miss it obtains the signed public package indexes
once per run. Set `CROSS_BULK_RELEASE_URL` to a trusted HTTPS mirror or to
an empty value for offline work. The default is
`https://emberbsd-pkg.oxteam.me`. Only a matching key can request a signed
archive. The SDK checks signatures, availability, size and SHA256. Ports
checks the package identity and resolved requirements before installation.
If no eligible archive is available the package builds locally.

`STATE/reuse` reports one result per completed node. The summary distinguishes
installed packages, local archives, signed downloads and builds. The package
log explains a source build from the available input and provider records.
A new project can have no previous receipt. See the
[SDK index contract](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/binary-catalog.md#reuse-target-packages-from-another-build).

A fresh stage records its digest in `.cross-bulk-start-inputs` before
package compilation so that an interrupted build can resume at the same
inputs. A successful ordinary build promotes that evidence to
`.cross-bulk-inputs`, which the source-archive record and the shared stages
check before the workdir is retired. Explicit stage-local recovery never
creates a completion record.
The shared LLVM, Qtbase and ICU stages also bind the expanded pair build fields.

Recipe and provider queries ignore pkgsrc’s generated phase makevars. An
interrupted build compares the same inputs it evaluated before configure and
resumes its retained objects when those inputs and the providers still match.
A kept `WRKDIR` (a failed or interrupted build) of another package name is
not reused by a bulk build: it stops with its objects preserved, and only the
owner's explicit scoped recovery (`package-install`) repackages them.
`patch-refresh` and `buildlink-refresh` invalidate the stage records.

pkgsrc supplies the dependency patterns in `.depends` and the installed names
in `.rdepends`. Every resolved provider, target or native, enters the key of
its consumer by its ABI (`scripts/cross_bulk_provider.py`), not by its bytes
or version; by its version and revision only when it installs an executable
that runs on the build host:

- an ELF shared object by its SONAME and its exported dynamic symbols with
  their versions, types and bindings and the sizes of exported data;
- a Mach-O dylib by its install name, compatibility version and exported
  symbols;
- an ELF or Mach-O executable by its path; a provider that runs on the build
  host (a tool, a bootstrap tool, or any provider of a native build) also by
  its full package name: a build tool such as `moc` can change its output with
  no interface change. A target package's executable does not run in a cross
  build;
- public headers (`include/`, `*.h`) by their C tokens: without comments, whitespace
  and the values of object-like version macros (a name with `VERSION` or
  `_VER`, but not `ABI`);
- pkg-config files, libtool archives and CMake files by their statements:
  without comment lines, and without the libtool `current`, `age` and
  `revision`;
- every other file (`*-config` scripts, static libraries, objects, data) by
  its full content and execute bits; documentation (`share/doc`, `man`,
  `info`, `share/gtk-doc`, `share/locale`) not at all;
- symbolic links by their targets, plus the package base name, the ABI fields
  of `+BUILD_INFO` and the install scripts.

The provider's own version is not part of its interface: in file names, link
targets, `PROVIDES` and text it is replaced by a token, and so are the minor
numbers of a shared object file name after its major (`libfoo.so.1.2.3` is
`libfoo.so.1`, `libfoo.1.2.3.dylib` is `libfoo.1.dylib`). The SONAME stays.
A version with no dot and fewer than four characters is not replaced.

So a library provider that was only rebuilt, or updated without an ABI
change, rebuilds no consumer; a new version or revision of a provider that
runs on the build host rebuilds its consumers. Static libraries change their
interface with their content. An ABI break must show in the interface: a
SONAME, an exported symbol or data size, or a header statement. Every
registered file is checked against its recorded checksum first; a difference
is an error, not a rebuild.

`scripts/compare-built-providers.py BEFORE.tgz AFTER.tgz` prints this ABI diff
for two archives of one provider: the changed interface files, added and
removed symbols, removed library names, `consumers` (`keep` or `rebuild`) and
`consumer_revision_bump`. Only a removed or renamed SONAME or install name
bumps the `PKGREVISION` of each consumer (see the revision rule in the
[top README](../../../README.md)); together with that bump, raise
`BUILDLINK_ABI_DEPENDS` of the provider in its `buildlink3.mk`. Any other ABI
change rebuilds the consumers under their names.

The key is `sha256("cross-bulk-reuse-key-v1", recipe digest, provider key)`.
After a successful build, `PACKAGES/reuse-keys/KEY` records `PKGNAME SHA256`
of the archive; the archive itself stays in `PACKAGES/All`, so the store adds
no copies. Before a package builds, `cross-bulk.sh` computes its key from the
current recipe and the providers pkgsrc resolves now. It reuses the archive
when the record exists, names the same package and the archive has that
SHA256, and the selected `pkg_info` finds the current runtime requirements in
the archive (and, when the package is installed, the same registration). Any
state directory reuses the store. An archive with other bytes is never
trusted: the package is built again. `STATE/done` retains the public package
path, full name and SHA256; `STATE/source-inputs` keeps the producer receipt
of a shared stage (below).

Leaves of the build graph, target packages that no other package of the
order needs, are only packaged (`package`, not `package-install`), unless the
sysroot already holds a version of the package: then the leaf is replaced like
any other package, so no stale build of it stays installed. When a
later order needs one, its verified archive is installed (pkgsrc
`real-package-install` with that archive) instead of being built. When the
sysroot holds another version of the package, the verified archive replaces it
(pkgsrc `replace-names` and `replace-destdir`, `pkg_add -U`), alone like every
replace; nothing is built.

An S3 publisher that shares this store uploads, for each key record, the
record (`reuse-keys/KEY`: `PKGNAME SHA256`) next to the archive it names, and
a consumer downloads the archive only after its SHA256 matches the record.
Because host paths (the host prefix, the cross tools and their paths) are
evaluated variables, hosts share keys only with the same layout.
For split packages the dependency query uses the packaging role that produced
the archive. A shared devel archive also binds the source producer's full
package name, archive SHA256, recipe and resolved providers. A later pass can
validate the devel archive after normal stage cleanup when that same source
producer verifies. A signed binary selection provides no local stage evidence.
If a retained consumer has no record of its nonempty resolved provider list,
the first pass preserves the objects. Preserve any required copy, then run
the selected pkgsrc recipe’s scoped `clean` target and the ordinary bulk build.
It compiles this consumer with current providers and writes both records.
A package-install from existing objects cannot establish how they were compiled.
The SDK's authenticated binary selections use their own exact installed-name
check. A selected ready binary consumes no compile slots. Among ready source
nodes, ties in remaining downstream chain length follow the original order.

The stage-local metadata path runs the install step of the package again. A Meson
install (`ninja install`) rebuilds outputs that are older than their inputs.
When the depends step installed newer dependency or tool packages (a newer
code generator, Python or library), Ninja compiles the affected objects
again, although the digest is the same. CMake builds skip this rebuild
(`CMAKE_SKIP_INSTALL_ALL_DEPENDENCY`).

After a manual edit in a `WRKDIR`, remove its `.cross-bulk-inputs`,
`.cross-bulk-start-inputs` and `.cross-bulk-providers`.

To see the decision for a kept `WRKDIR` without changing it, run:

```sh
python3 scripts/cross-bulk-workdir.py --explain WRKDIR PKGBASE \
    PKGVERSION_NOREV PKGNAME [DIGEST]
```

The JSON (`ports-workdir-explanation-v1`) names the `decision` (`fresh`,
`same`, `pre-extract`, `incompatible` or `preserve-and-stop`), the `reason`, the
latest phase cookie and its package name, whether the record exists and
matches `DIGEST`, the handling of the record (`inputs_record`: `write`,
`same` or `unchanged`) and the next step. It exits 0 whenever it
reports a decision, also for `preserve-and-stop`. A revision change reports
`preserve-and-stop`. The bulk build still checks the dependency lists after a
`same` decision; `--explain` does not.

`python3 scripts/tests/test_cross_bulk_inputs.py` checks the digest.
Set `EMBERBSD_BMAKE=/absolute/bmake` to run its real `.PARSEDIR`
relocation check. Otherwise it uses `bmake` from `PATH` or skips that check.
`scripts/tests/test_cross_bulk_inputs_export.py` checks real recipes (Python,
Mesa, Qtbase, LMDB) in a scratch export that `CROSS_BULK_TEST_PKGSRC` and
`CROSS_BULK_TEST_MAKECONF` name; the test edits recipe files and restores them.
`python3 scripts/tests/test_cross_bulk_workdir.py` checks the `WRKDIR`
decisions. `scripts/tests/cross-bulk-kept-workdir.sh NEW_OUTPUT` checks that a
revision change compiles both roles again, and that a kept `WRKDIR` resumes,
stops on a revision change and accepts stage-local recovery without a record.

## Cached file-check recovery

The common export makes each file-check result depend on its output directory.
`error-clean` can remove `.error` while the before/after file lists remain cached.
The check then recreates that directory through the existing pkgsrc target.
File, prefix, configuration-directory and variable-data checks remain enabled.

Run this check from the repository root:

```sh
BMAKE=/absolute/bmake sh profiles/common-build-tools/tests/check-error-dir.sh \
    /absolute/unpatched-pkgsrc /absolute/new-results
```

The regression uses real pkgsrc make fragments. It reproduces the original
failure, accepts a valid payload and rejects five invalid payloads.
It also checks all four direct writer targets and preserves the build cookie.

## Stale package records

A reused work directory can keep the PLIST and `+BUILD_INFO` of an earlier version.
The cross ELF check also resolved a missing object through the sysroot.
Then the new package kept `PROVIDES` entries for libraries it did not install.
The common export generates the PLIST and package metadata again for each install.
Each listed object must exist in `DESTDIR`.
Each `PROVIDES` entry must be in the PLIST and must exist in `DESTDIR`.

Run this check from the repository root:

```sh
BMAKE=/absolute/bmake sh profiles/common-build-tools/tests/stale-metadata.sh \
    /absolute/unpatched-pkgsrc /absolute/new-results
```

The regression uses real pkgsrc make fragments. It reproduces the sysroot fallback,
checks the install target order and checks four `PROVIDES` cases.

The ncurses 6.6 export inventories both regular terminfo files and symbolic
aliases. A native `tic` can use relative symbolic links during a cross install.
The original recipe lists only regular files, so normal `check-files` rejects
those installed aliases. The patch does not follow links or change `tic`.

Run the regression against an unpatched ncurses recipe and an actual installed
stage. It copies the stage into new private directories and invokes the normal
`post-install`, `plist` and `check-files` targets:

```sh
BMAKE=/absolute/host/bin/bmake ruby profiles/common-build-tools/tests/ncurses-terminfo.rb \
    /absolute/prepared-pkgsrc /absolute/cross.mk.conf \
    /absolute/ncurses-work/.destdir /absolute/new-terminfo-results
```

The AArch64 stage checked on 2026-10-18 contains 1861 regular entries and 1038
aliases. The original check rejects exactly those aliases; the patched check
accepts all 2899 entries. Extra-file and missing-alias controls still fail.
The test verifies that input aliases resolve within the staged database.
This is a packing-list check, not package installation or target execution.

The cross profile exports `LC_ALL=C` and selects `gsort` from the native prefix.
pkgsrc passes `TOOLS_SORT` as one executable to its libtool PLIST expander.
An `env` command in the tool path drops shared and static library entries.
This check exercises the actual PLIST target under a non-C caller locale:

```sh
BMAKE=/absolute/host/bin/bmake ruby profiles/common-build-tools/tests/cross-sort.rb \
    /absolute/prepared-pkgsrc /absolute/cross.mk.conf /absolute/new-sort-results
```

Its staged files test PLIST processing; they are not target ELF evidence.

## GCC 16.2 installed FFTW, Readline and ncurses

On 2026-10-18 the ordinary `math/fftw`, `devel/ncurses` and `devel/readline`
recipes cross-built `fftw-3.3.11`, `ncurses-6.6` and `readline-8.3nb1`
with GCC 16.2.0 for the pinned E34 AArch64 sysroot. The packages retain
normal pkgsrc ownership and dependencies on the runtime-only GCC16 package.
Use the cross configuration above and each recipe's normal `package` target;
install the resulting archives with target `pkg_add`, with ncurses before
Readline. Host tool installation and target installation are separate.
For an archive rebuilt under the same package version, use `pkg_add -U`.
An ordinary `pkg_add -u` can return success without replacing that version.

The installed [FFTW contract](../../../probes/fftw/README.md#numerical-contract)
passes for double/float and pthread/OpenMP: four consumers, each checking
analytical spectra, inverse recovery, real transforms and two workers.
The upstream double and float `bench` verification sets also pass.
Deleting FFTW makes two consumers fail with the expected missing-library
diagnostic. Reinstallation restores all four and passes package integrity.

The unchanged Readline 8.3 `examples/rltest.c` runs against installed
`libreadline.so.8` and `libncurses.so.6`. Pipe input and an actual SSH PTY
pass input/history checks. In the PTY, backspace changes `betx` to `beta`,
Ctrl-P recalls it, and the upstream history listing reports both entries.
Deleting Readline produces the expected loader refusal; reinstalling ncurses
and Readline restores the consumer. All three packages pass `pkg_admin check`.
All 3976 package payload entries match the archives, SDK and installed VM:
regular-file SHA256 hashes, symbolic-link targets and permission modes.
The six FFTW DSOs, Readline/history, five ncurses DSOs and GCC16
`libgomp.so.1`/`libgcc_s.so.1` also pass a separate 15-library hash comparison.

The fresh ordinary ncurses archive contains 1861 regular terminfo entries
and 1038 relative aliases. All 2899 entries match the SDK and installed VM.
The earlier archive omitted those aliases and failed `nxterm` lookup.
The replacement passes `infocmp nxterm`; `tput -Tnxterm colors` returns eight.
Readline PTY editing and history also pass with this replacement.
The full packing-list and installed-package checks retain their distinct scope.

The FFTW, ncurses and Readline `.la` files still contain absolute SDK search paths.
Repairing that cross-build metadata and producing portable replacement
archives remain pending; the ELF runtime checks above do not verify `.la`
portability. Full ncurses terminal coverage, upstream library suites,
physical-board performance and KiCad integration remain separate.

### Archive identities on cross hosts

The common cross profile requires native pkg_install 20260227nb8 or newer.
It writes numeric root IDs through `pkg_create -u '#0' -g '#0'`.
The archive omits user and group names for numeric selections. This avoids
host NSS lookup of target accounts such as wheel. Logical install ownership
remains `REAL_ROOT_USER=root` and `REAL_ROOT_GROUP=wheel`.
`PKG_CREATE_OWNER` and `PKG_CREATE_GROUP` control archive defaults independently.
Named ownership and explicit named PLIST entries retain their existing lookup.

Run the archive regression with the newly built native pkg_create:

```sh
python3 profiles/common-build-tools/tests/pkg-create-numeric-owner.py \
    --pkg-create /absolute/native/pkg_create --work /absolute/new-owner-check
```

The optional `--valgrind /absolute/valgrind` checks the same real operations
under Memcheck. Invalid numeric selections must return status 2.

### Installed Bash loadable metadata

Cross NetBSD Bash 5.3.20nb1 installs a target-native `Makefile.inc`.
Its install commands use target `/usr/bin/install` and ordinary file modes.
It contains no host owner/group arguments or producer build directory.
The loadable compiler follows the caller's CC, with the native cc default.
Build-time commands and ordinary native packaging remain unchanged.

```sh
python3 profiles/common-build-tools/tests/bash-loadable-metadata.py \
    --stage /absolute/bash-stage/usr/pkg \
    --source /absolute/bash-source/examples/loadables \
    --make /absolute/native/gmake --cc /absolute/cross/clang \
    --readelf /absolute/native/llvm-readelf --work /absolute/new-loadable-check \
    --forbid /absolute/native-prefix --forbid /absolute/producer-objects
```

The check uses the actual installed sample and unmodified upstream hello source.
It builds an AArch64 shared object. It does not execute the target module.
