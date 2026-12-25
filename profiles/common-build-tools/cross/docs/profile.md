# Cross profile and prerequisites

Host controllers use Python 3.15 and the standard-library SDK API version 1.
Set `EMBERBSD_SDK_SOURCE=/absolute/EmberBSD-SDK`, or pass `--sdk-source` to
the controller. Run these host tools with `python3 -B`. Target run scripts
remain POSIX shell and do not require host Python on the device.
The host entrypoints handle INT, TERM and HUP. Signal exits use `128 + signal`.
Completed producer failures retain their exit status. Imports do not install
handlers. If the SDK cannot prove the producer session has stopped, it raises
`ProcessOwnershipError`. Preserve the affected work for a process audit.

This profile defaults to Clang for EmberBSD/AArch64, amd64 or earmv7hf pkgsrc
packages.
It selects `USE_CROSS_COMPILE?=yes` before the shared package defaults,
so their Darwin native block (Mach-O load commands, graphviz without gd)
stays with native builds; `tests/cross-darwin-native-defaults.sh BMAKE
NEW_DIRECTORY` checks this.
Target packages use `X11_TYPE=modular` by default. Ports supplies the X11
libraries when a selected package needs them. A target sysroot that includes
base X11 can select `X11_TYPE=native` in its make configuration.
It uses the selected native Ports prefix for host tools and the SDK's prepared
Clang application toolchain plus completed target sysroot for target tools.
GCC 16.2 remains an explicit profile choice documented in the
[GCC cross compiler guide](../../../development-toolchain/cross/README.md).
The retained NetBSD 11 ABI and target triplet identify compatibility,
not an upstream OS build. Follow the [sysroot provenance rules](../sysroot.md).
The binary profile builds `misc/py-installer` with POSIX entry-point scripts.
For a source-built EmberBSD system that also generates Windows entry points,
set `PKG_OPTIONS.py-installer=windows-launchers` in the make configuration.
The native package and the generic pkgsrc recipe include all launcher templates.

The compiler and build tools execute on macOS; installed packages are tested
on EmberBSD. Python, Meson and Ninja are among the
[accepted target packages](../validation.md). LLVM23 core also passes
[installed C API and JITLink acceptance](../../llvm-family.md#cross-build-and-accepted-core)
on Zero 3W. A complete Clang-built base userland and compiler-family consumer
migration remain pending. The separate GCC16 acceptance records describe that
implementation; they do not establish Clang runtime acceptance.

The new [Clang builtins bootstrap](../../../../pkgsrc/lang/llvm/README.runtime.md)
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

The [pkg-config environment](../pkgconfig.md) roots target compile/link search
paths in the selected SDK. Runtime paths retain their installed target prefix.
Explicit C++ imports select the installed GCC16 runtime before the base runtime.
The real GCC16/CMake regressions also verify unchanged native discovery.

The [shared font roles](../font-runtime-roles.md) keep native font compilers and
target runtime indexers separate in both package install frameworks. Actual
native/cross metadata checks retain the strict unsupported run-tool refusal.

## Prerequisites

Prepare these separate directories, outside Git:

- The selected native Ports host prefix and its generated native-tool mapping.
- A completed SDK Clang application sysroot for `aarch64`, `amd64` or
  `earmv7hf`, and the
  matching SDK source and native host prefix used to prepare cross tools.
- For the explicit GCC profile only: a working GCC16 cross prefix and matching
  runtime provider, as described in the [GCC cross compiler guide](../../../development-toolchain/cross/README.md).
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
  The bootstrap must also own native `cmake-4.5.2` built from the same export
  (`bmake -C export/devel/cmake MAKECONF=`*host*`/etc/mk.conf package-install`).
  Ports recipes set `CMAKE_REQD` to 4.4.4, and the native Mesa generator build
  requires this package. The registered native package then satisfies the
  `cmake>=4.4.4` tool dependencies of cross packages. Do not use a CMake from
  another package manager.
- `devel/ccache` in the native host prefix. `ember-sdk install --set sdk-c` installs it with the host Clang. Every Clang cross build uses it; without it the package fails with a clear message. See [ccache](shared-builds.md#ccache).
- A target sysroot with headers, complete base libraries and development
  files (including `libintl`), the selected compiler family's coherent runtime
  provider and target package database.
  For Info manuals, use the target base `/usr/bin/install-info` when it is present. If the target base omits it, pkgsrc supplies `pkgtools/pkg_install-info` as a target run dependency. The cross profile writes `/usr/pkg/bin/pkg_install-info` into package lifecycle scripts; it never substitutes the build-host helper.

### GCC16 runtime and OpenMP provider selection

For the explicit GCC16 profile and AArch64 or amd64 application images, select `EMBERBSD_GCC16_RUNTIME_PROVIDER=runtime`.
The [runtime-only provider](../../../development-toolchain/runtime/README.md)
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
The [focused substitution check](../../tests/pkg-alternatives-runtime.py) compares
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
The [real specs-selection regression](../openmp-spec.md) compares the historical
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

The default remains AArch64. For amd64 or earmv7hf, pass `--target amd64`
or `--target earmv7hf` before paths.
Also set the matching `EMBERBSD_CROSS_TARGET` in the cross MAKECONF.
`amd64` selects `MACHINE_ARCH=x86_64` and the `x86_64--netbsd` compiler and
CRT paths. `earmv7hf` selects `MACHINE_ARCH=earmv7hf` and the
`armv7--netbsdelf-eabihf` compiler and CRT paths and uses the full Clang
LLVM runtime of the earmv7hf OS build.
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

To build static C libraries for an RV32 board, set `EMBERBSD_CROSS_TARGET=riscv32`,
`EMBERBSD_CROSS_LIBC_MODE=static`, `EMBERBSD_CROSS_FUNCTION_SECTIONS=yes` and the
package options, for example:

```make
PKG_OPTIONS.wolfssl= appliance cryptodev -shared -tests
PKG_OPTIONS.curl= appliance wolfssl inet6 -openssl -idn -http2
```

The base of the C foundation has only `libc.a`. `www/curl` also needs `libm.a`.
Thus use a copy of the `dest` directory of a static network root as the sysroot,
and give the foundation base to `prepare-tools.py` with `--c-foundation-base`.
Use `cross-bulk.sh selected-build`: `build` does not install the packages of the
list. The libraries are then in `SYSROOT/usr/pkg`.

The [root certificate recipe](../rootcerts.md) separates native data generators
from the explicit NetBSD 11 full-base script contract. The compiler SDK does
not need target command binaries for that data-only package.

OpenSSL uses explicit upstream `BSD-x86_64` and `BSD-aarch64` Configure targets
for NetBSD cross builds. OpenSSL 3.6's automatic `config` path reads host
`POSIX::uname` and ignores the older target environment variables. Native
selection stays unchanged. Unsupported NetBSD cross architectures fail before
the build. Assembly, shared libraries and package checks remain enabled.
The [focused regression](../../tests/openssl-target.rb) uses real pkgsrc metadata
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
