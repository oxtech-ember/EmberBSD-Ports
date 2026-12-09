# Select the native Ports prefix

The native toolset is the ordinary Ports installation, commonly named
`host-pkg-llvm`. Build its packages with native Clang and LLVM from Ports.
The cross SDK uses these installed host tools.
There is no separate qualification, seed acceptance, tool inventory hash,
or producer receipt requirement for this path.

The SDK owns `native_toolset.load_host_prefix(prefix, required_roles=...)`.
It checks that selected tools resolve inside the prefix, run on the host,
and keep the compiler's executable components inside the same prefix.
Ports maps those paths to pkgsrc variables.
Read the [SDK tool selection contract](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/tool-selection.md).

Clang is the default. Select `--compiler-family gcc` explicitly for a native
GCC prefix. The cross target chooses its compiler independently.

Set `EMBERBSD_HOST_PREFIX` for the native LLVM generator controllers.
Set `EMBERBSD_HOST_COMPILER_FAMILY=gcc` only for the explicit GCC alternative.
Run them with Python from that prefix. Explicit `HOST_CC`, `HOST_CXX`,
`HOST_PYTHON`, CMake and Ninja arguments must match the selected tools.
Native Clang table generation also selects `llvm-config` and `llvm-tblgen`
from this prefix. Builds and generator version queries search only the prefix.

The normal selection requires the Ports `fetch` client. To build the first
`net/libfetch` and `net/fetch` from already available sources, explicitly
select `--fetch-mode manual` when generating the include and set
`EMBERBSD_HOST_FETCH_MODE=manual` in MAKECONF. A missing archive then fails
instead of using a system downloader. After installing fetch, regenerate the
normal include and omit the manual selection.

For HTTPS acquisition, install the common `security/mozilla-rootcerts-openssl`
package with its `security/mozilla-rootcerts` input into the prefix. This
populates the selected OpenSSL trust store used by the Ports fetch client.
The full Darwin bootstrap includes these packages; a compiler-only bootstrap
needs them when completing the native tools manually.

## Initial Linux bootstrap

On a fresh Linux host, explicitly select an official native Clang/LLVM seed,
its runtime and the required host utilities for the bootstrap. For example,
when that seed provides the following executable paths, write a private
bootstrap fragment and run the exported pkgsrc bootstrap:

```sh
cat > /absolute/bootstrap-tools.mk <<'EOF'
TOOLS_PATH.readelf=/absolute/llvm-seed/bin/llvm-readelf
EOF
CC=/absolute/llvm-seed/bin/clang CXX=/absolute/llvm-seed/bin/clang++ \
CPP='/absolute/llvm-seed/bin/clang -E' CLANGBASE=/absolute/llvm-seed \
    /absolute/exported-pkgsrc/bootstrap/bootstrap --unprivileged \
    --compiler clang --prefix /absolute/host-pkg-llvm \
    --workdir /absolute/common-build/native/bootstrap \
    --pkgdbdir /absolute/host-pkg-llvm/pkgdb \
    --bootstrap-mk-fragment /absolute/bootstrap-tools.mk
```

Use the real seed paths and host ABI, with any other needed bootstrap inputs
explicitly selected. The fragment is read only for bootstrap packages;
`--mk-fragment` remains the separate installed package configuration input.
The installed package configuration must include the exported
`EMBERBSD-DEFAULTS-MK.CONF` as well as the bootstrap-generated pkgsrc settings.
These are separate from a later SDK-generated native-tool include.
For initial nested builds select `PKG_AR`, `PKG_RANLIB`, `PKG_NM`, `PKG_STRIP`,
`PKG_LD` and `PKG_AS`, their ordinary make aliases, and the corresponding
`TOOLS_PLATFORM` variables. For example, `AR` alone does not select pkgsrc's
`TOOLS_PLATFORM.ar`; configure scripts can otherwise find no usable `ar`.
Keep `TOOLS_PATH.readelf` selected in the installed configuration too.
Use the seed's LLVM archive tools and the explicitly selected host assembler
and linker. These initial providers do not qualify the final native prefix.

Install `shells/mksh` before building native CMake. Then select that prefix's
`bin/mksh` as `SH`, `CONFIG_SHELL` and `TOOLS_PLATFORM.sh` in the initial package
configuration. The common CMake recipe uses this selection for generated Unix
Makefiles. A CMake initially built with the host `/bin/sh` must be rebuilt with
the prefix shell before ordinary prefix-only builds. Check the generated
Makefile's `SHELL`, not only `cmake --version`.
For an initial `net/libfetch` and `net/fetch` build, select
`PKG_OPTIONS.libfetch+=openssl` and install the Mozilla CA packages described
above. The normal native profile sets this option after bootstrap.

Follow the [gettext bootstrap composition](../gettext-bootstrap.md) before
building a dependency closure that needs GLib and gettext style support.
Use a control Python with `ctypes`, `ssl` and the compression modules required
by the selected archives (`lzma` for LLVM's xz archive).
For the initial native tool closure, set `EMBERBSD_NATIVE_BOOTSTRAP=yes` in
its pkgsrc make configuration. The common lz4 recipe then uses upstream GNU
Make without CMake package metadata, breaking the cmake → libarchive → zstd
→ lz4 cycle. This selector is refused for cross builds; the existing Darwin
selector remains supported. Once CMake is available, remove the selector and
replace the transitional lz4 package with the ordinary full CMake package of
the same version before consumers require its CMake metadata. This lifecycle
has not yet been validated by a complete native bootstrap and replacement.

Both fragment options accept `--option=FILE` as well. A missing or unreadable bootstrap fragment
fails. Source-only fragment tests do not establish a complete native LLVM
bootstrap or a usable SDK.

`python3 profiles/development-toolchain/tests/bootstrap-fragments.py
--bootstrap /absolute/exported-pkgsrc/bootstrap/bootstrap --shell /bin/sh`
checks fragment routing and refusal without compiling.

## Configure pkgsrc

Generate the ordinary make-variable include with the selected Python:

```sh
/absolute/host-pkg-llvm/bin/python3.15 -B -E -S \
    profiles/common-build-tools/cross/prepare-native-tools.py \
    --sdk-source /absolute/EmberBSD-SDK write \
    --host-prefix /absolute/host-pkg-llvm --output /absolute/host-tools.mk
```

At startup, cross-bulk adds tools from newly installed native packages to the generated include.
It accepts the old include only if every byte matches the previous selection with the same prefix and ABI.
After a native install or replacement, cross-bulk checks the package file list.
If the package supplies or replaces host commands, it refreshes the bindings before dependent packages start.
Library-only installs and package-only builds skip this check of the bindings.
An unchanged selection reuses the file. Use `verify --makeconf FILE` for a read-only check.
Use `refresh --makeconf FILE` with the original selection options to accept installed additions.

For a Darwin host ABI, pass the same explicit flags when generating the include
and in the pkgsrc make configuration. `native-tools.mk` verifies this selection
and incorporates these values in `EMBERBSD_NATIVE_TOOLSET_VERIFIED`:

```sh
EMBERBSD_HOST_ABI_CPPFLAGS='-isysroot /Library/Developer/CommandLineTools/SDKs/MacOSX.sdk -mmacosx-version-min=27.0'
/absolute/host/bin/python3.15 -B -E -S \
    profiles/common-build-tools/cross/prepare-native-tools.py \
    --sdk-source /absolute/EmberBSD-SDK write \
    --host-prefix /absolute/host \
    --host-abi-cppflags="$EMBERBSD_HOST_ABI_CPPFLAGS" \
    --output /absolute/host-tools.mk
```

Set `EMBERBSD_HOST_ABI_CPPFLAGS` to the same value in the selected pkgsrc
make configuration. Set the other `EMBERBSD_HOST_ABI_CFLAGS`,
`EMBERBSD_HOST_ABI_CXXFLAGS`, and `EMBERBSD_HOST_ABI_LDFLAGS` variables when
needed, and pass their matching `--host-abi-*` options to the generator.

The command writes one configuration file. Rerun it after changing the
selected prefix or its tool paths. It replaces that file atomically.
It does not create a report, certificate or toolset descriptor.

The native Qt mapping is optional. When `qt6/bin/qtpaths` exists below the
prefix, the file sets `EMBERBSD_QT_HOST_PATH` and `EMBERBSD_QT_HOST_LIBEXECS`.
A `qtpaths` that cannot run, or that names a directory outside the prefix,
is refused. Without `qtpaths` the file has no Qt variables. A cross Qt module
then builds the native `x11/qt6-qtbase` through the `TOOL_DEPENDS` in
`x11/qt6-qtbase/host-tools.mk`, and cross-bulk refreshes this file after
that install.

On a Darwin host the file also sets the Mach-O tools that native CMake
recursion needs (see `../README.md`). `EMBERBSD_DARWIN_INSTALL_NAME_TOOL` and
`EMBERBSD_DARWIN_TAPI` select `bin/llvm-install-name-tool` and
`bin/llvm-readtapi` from the prefix, and `EMBERBSD_DARWIN_TAPI_KIND` is
`llvm-readtapi`. `MACHO_LIPO` and `MACHO_OTOOL`, used by Mach-O package
metadata and by `lang/rust-bin`, select `bin/llvm-lipo` and `bin/llvm-otool`
(see `../macho-metadata.md`). `EMBERBSD_DARWIN_LIBTOOL` selects
`bin/llvm-libtool-darwin` for recipes that create static libraries with Darwin
libtool, such as the Boost toolchain in `meta-pkgs/boost`, which requires it
whenever `EMBERBSD_HOST_PREFIX` is set. `EMBERBSD_DARWIN_DSYMUTIL` selects
`bin/dsymutil`, which native Darwin `lang/llvm` and `lang/clang` require (see
`../llvm-family.md`). A prefix without any of these tools is refused.
`EMBERBSD_DARWIN_TOOL.codesign` names the macOS signature verification
service `/usr/bin/codesign`, which `lang/rust-bin` uses to check the ad hoc
signatures it rewrites; a host without it is refused. `OSX_SDK_PATH`
keeps the pkgsrc Darwin default from `/usr/bin/xcrun`; set it in MAKECONF
to select another SDK.

Set these values before including the common native or cross profile:

```make
EMBERBSD_SDK_SOURCE=/absolute/EmberBSD-SDK
EMBERBSD_HOST_PREFIX=/absolute/host-pkg-llvm
EMBERBSD_HOST_COMPILER_FAMILY=clang
EMBERBSD_NATIVE_TOOLSET_MAKECONF=/absolute/host-tools.mk
```

`EMBERBSD_HOST_PYTHON` defaults to `${EMBERBSD_HOST_PREFIX}/bin/python3.15`.
Set it explicitly when the selected Python has another path.
The adapter checks that its interpreter is the prefix's selected Python.
Both profiles share the same SDK verification include and check the generated assignments before using them. Conflicting
native compiler, tool and ABI overrides fail. No hash or read-only mode is required.

The include also selects the common `nawk` executable and exports its path
as `EMBERBSD_NATIVE_AWK`. Recursive early platform probes use it before
loading their MAKECONF. This preserves the native prefix when no bare `awk`
command exists in its PATH.
The macOS release probes for `NATIVE_OPSYS_VERSION` and `OSX_VERSION` run
`/usr/bin/sw_vers`, a system command outside that PATH.

The verification runs once per selection. A successful parse exports
`EMBERBSD_NATIVE_TOOLSET_VERIFIED`, so its recursive queries skip the
verifier. `scripts/cross-bulk.sh` verifies once at the start of a run and
passes the result to each of its bmake calls. Rerun the helper after
changing the prefix or the generated include.

With a selected toolset, the exported `mk/tools/tools.Darwin.mk` does not
ask Xcode (`xcrun`) for `yacc` and `m4`. The include supplies `yacc`, and
pkgsrc takes a declared `m4` from the host prefix. Without a selection, the
Darwin lookups are unchanged. `tests/darwin-native-toolset-xcode.sh
EXPORTED_PKGSRC BMAKE NEW_WORK` counts the lookups with a stub.

The generated include retains the selected host compiler family. A conflicting
family fails. `clang-as` supplies the integrated assembler where a producer
accepts only one executable path. Native compiler commands retain host ABI flags. Target flags and sysroot
settings stay separate. `CC_FOR_BUILD` and `CXX_FOR_BUILD` contain complete
native compile/link commands. `HOST_CC` and `HOST_CXX` contain executable paths.
The native profile additionally requires `PREFIX=LOCALBASE=EMBERBSD_HOST_PREFIX` and selects that family for ordinary pkgsrc compiler wrappers. The include selects a prefix-only PATH; pkgsrc adds its generated wrappers.
Source archive checksums, package checks and target ABI checks remain enabled.

## Checks

In the native dependency recursion the include also creates `ar`, `ranlib`
and `nm` commands in the package tools directory for the selected
`TOOLS_PLATFORM` tools. The prefix has only the `llvm-` names, while upstream
configure scripts and Makefiles call these by name; without them
`AC_CHECK_TOOL(AR, ar, false)` selects `false`. Cross builds get the target
commands from `mk/tools/cross.NetBSD.mk`.
The `ranlib` command is `llvm-ranlib`, which accepts no cctools options.
OpenSSL's darwin64 Configure targets call `ranlib -c`, so
[`pkgsrc-openssl-darwin-ranlib.patch`](../patches/pkgsrc-openssl-darwin-ranlib.patch)
passes `RANLIB=ranlib` when the selected ranlib is `llvm-ranlib`; its archive
symbol table already lists common symbols. `scripts/tests/openssl-darwin-ranlib.sh`
reads the exported configure environment.
`tests/native-archiver-commands.py` builds a native recipe that calls `ar`
by name.
The same generated include selects `llvm-install-name-tool` but does not
create an `install_name_tool` command. GNU `libtool-reloc` runs that name.
The native profile in `mk.conf` publishes it, executing the selected file
so the basename stays `llvm-install-name-tool`. An existing `host-tools.mk`
does not need to be regenerated. Cross builds do not include that profile.
`tests/darwin-native-install-name-tool.py` reads this MAKECONF chain.

`tests/native-toolset-selection.py` checks the LLVM command and environment
with API doubles. `tests/native-toolset-make.py` checks the make mapping,
atomic rewrites, the optional Qt mapping, the Darwin Mach-O tool mapping
and rejection of stale or conflicting inputs.
These tests do not build a compiler or establish target runtime behavior.

For a nested host phase that must search command names without target wrappers,
`prepare-native-tools.py aliases --host-prefix PREFIX --output NEW_DIRECTORY`
creates aliases to the checked native roles. Its `make` alias selects GNU make;
`awk`, `ar`, `ranlib`, `ld`, `cc`, `c++` and `sh` select their native roles.
The returned path consists of that directory and the selected prefix paths.
Select the SDK source as for `write`; the caller owns the output directory.

To use the selected native Darwin libc++ for cross-build host tools, pass the
same explicit SDK binding record used by the native MAKECONF:

```sh
/absolute/host-pkg-llvm/bin/python3.15 -B -E -S \
    profiles/common-build-tools/cross/prepare-native-tools.py \
    --sdk-source /absolute/EmberBSD-SDK write \
    --host-prefix /absolute/host-pkg-llvm \
    --native-cxx-binding-record /absolute/native-binding/commands.json \
    --output /absolute/host-tools.mk
```

Set `EMBERBSD_NATIVE_CXX_BINDING_RECORD` to that record before including the
native mapping. Its verifier checks the selected host compiler and runtime;
`HOST_CC`, `HOST_CXX`, `HOST_CPP`, the cross-build host compiler commands and
optional host aliases then use the same SDK binding. Its selected ABI flags are
applied once by the adapters. Target compiler commands and sysroot
remain independent. Omit this selection to keep the previous native mapping.

For a native ABI replacement stage, pass `--native-cxx-stage-root` when writing
or verifying the mapping, and set `EMBERBSD_NATIVE_CXX_STAGE_ROOT` to that same
root before including it. The host tools still come from the selected host
prefix; the v4 binding's C++ runtime must be under the corresponding prefix
inside that stage. A stage requires the SDK ABI identity API and is never
selected implicitly. Stage and active prefix must not overlap. This mapping
does not make old C++ libraries or generated objects compatible with the new
ABI; rebuild the affected closure before linking or running its consumers.
