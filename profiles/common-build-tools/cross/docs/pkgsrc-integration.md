# Cross pkgsrc integration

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
# Optional: amd64 or earmv7hf rather than the AArch64 default.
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
See the [Xwayland lifecycle](../../../../pkgsrc/wayland/xwayland/README.md#shared-socket-directories).

Package scripts substitute target `/usr/bin/sort` through `_CROSS_FILES_SUBST`.
The host wrapper path must never enter the installed scripts.
If a recipe selects GNU tar for extraction, the build uses the host tool.
The target hooks use `$LOCALBASE/bin/gtar` for `@GTAR@`.
A hook that executes GNU tar must declare a run-time dependency on
`archivers/gtar-base`. Extraction alone adds no run-time dependency.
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
Prepare its [make-variable include](../native-toolset.md) before package metadata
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
[host prefix include](../native-toolset.md). Source fixtures alone do not establish them.

The mDNSResponder version probe reads the target sysroot header during cross
builds and the host header during native dependency recursion.
The [mDNSResponder build contract](../mdns-build-tools.md) selects Apple's current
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

The [Python recipe](../../python.md) validates the matching host interpreter and
keeps installed extension metadata on the target side. SQLite and zstd
receive explicit target platform settings during cross compilation.
The [ICU runtime and SDK split](../icu.md) keeps matching native generators on
the host. Cross runtime images contain shared libraries and user commands.
The exact SDK dependency retains `icu-config`, headers, generators and build
metadata in the host sysroot. The metadata regression remains
`tests/icu-cross-metadata.sh`; resource fixtures are now generated on the host.

Cross Ninja uses the matching native Ninja and Python to generate and build
for the target platform. Its normal native bootstrap is retained; the cross
build does not execute the newly linked target binary. The target package
declares its Python dependency for the installed browse tool.
