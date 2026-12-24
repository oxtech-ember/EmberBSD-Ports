# Common protobuf and Abseil packages

Read the current version and package split in the shared [protobuf recipe](../../../pkgsrc/devel/protobuf/Makefile).
The [host generator contract](../../../pkgsrc/devel/protobuf/host-protoc.mk)
checks the exact native `protoc` version. Read [source pins](../sources.tsv)
and recipe `distinfo` files for archive and patch checksums. Keep the runtime,
development package and native generator on that same provider.

Native protobuf keeps its existing full package. For NetBSD cross builds, the
runtime package owns the shared libraries, their links and upstream
protobuf/utf8_range license texts. It installs no generators. The separate
development package owns headers, schemas, target generators, the static UPB
archive and CMake/pkg-config files. It requires the matching runtime package.

Install both packages in the development-host sysroot. Install only the runtime
package in an execution-only image. Each recipe performs a genuine complete
upstream build and installation, then checks the exhaustive, disjoint PLIST
partition before selecting its stage. No files or imported CMake targets are
disabled. Both use common Abseil and zlib 1.3.2 with gzip support enabled.
The source partition checks are separate from ordinary package acceptance.

Four reviewed [source repairs](../../../probes/kicad/protobuf/README.md) release
the CLI descriptor registry after it exits and propagate UPB allocation failure
for the message, repeated field and scalar string clone paths. The recipe reuses
those public patch files through relative links. The export checks that each
link stays in the repository and that each patch matches its distinfo
checksum. Then it copies the links as normal pkgsrc patches.
It also keeps the two canonical pkgsrc portability patches.

Abseil keeps the five canonical pkgsrc C++ patches. Its additional CMake repair
preserves the `execinfo` dependency without embedding the build sysroot in
installed metadata. For cross NetBSD, it accepts a found `libexecinfo` only in
one of the compiler's real implicit library directories. It compares canonical
directory paths, then uses `-lexecinfo` in both the option and its generator
expression condition. A found nonstandard provider fails explicitly. Missing
`execinfo` and native builds retain the upstream optional behavior.

The Abseil stack-trace repair selects its existing generic `backtrace`
implementation on NetBSD. Upstream otherwise selects the empty implementation
on this platform. Thread-local recursion and early-initialization guards stay
upstream-owned. The installed consumer in `tests/abseil-consumer` requires a
known string result and a nonempty bounded stack trace. In the AArch64 VM,
the same GCC16 consumer returns zero frames with the original selection and
three non-null frames after repair. Loaded libraries match their recorded
hashes, including the common GCC16 runtime and base `libexecinfo.so.0`.
This source-probe result does not establish ordinary package acceptance.

The generic implementation retains its upstream 64-frame limit. It does not
recover frame sizes or context, and keeps its documented allocation and signal
limitations. The consumer checks non-null addresses, not symbolic frame identity.

The [common cross profile](README.md) supplies the target identity, sysroot and
CMake search modes. Build programs stay native. Headers, libraries and package
configuration files stay inside the target search roots. Native dependency
recursion receives none of these cross settings.

## Native generator for a cross consumer

Include `../../devel/protobuf/host-protoc.mk` only in consumers that generate
source files. Keep their normal protobuf buildlink dependency. Cross buildlink
adds the SDK package as a build-only dependency; it keeps the shared runtime
as the installed dependency. The host-tool fragment uses a genuine native
package at the version set by the shared provider contract. It does not add a
host generator dependency to library-only consumers or to protobuf itself.

An already built native generator can be selected explicitly:

```make
EMBERBSD_BUILD_PROTOC=/absolute/native/bin/protoc
EMBERBSD_BUILD_PROTOC_SHA256=<verified SHA256 of that executable>
```

The pre-configure check verifies the exact hash before execution and requires
the `libprotoc` version set by the shared provider contract. It creates no
package metadata for an external executable.
The fragment sets `PROTOC_FOR_BUILD`, `PROTOC` in the build environments and
CMake's `Protobuf_PROTOC_EXECUTABLE`. A consumer that calls config-mode
`protobuf_generate()` must also pass `PROTOC_EXE` with that native executable.
Use the selected native executable for cross-build code generation; keep imported target `protobuf::protoc` for target use.

KiCad uses `Protobuf_PROTOC_EXECUTABLE` to generate its API. Its top-level
CMake selects `protobuf::protoc` only when that variable is unset.
Use the [KiCad dependency check](../../common-graphics/cross/README.md)
to verify the Protobuf requirements in the prepared tree.

When a shared library SONAME changes, rebuild all affected runtime consumers.
Check their `REQUIRES` entries against the new provider. Publish the provider
and consumers in one catalog update.

## Update a split installation after an ABI change

`protobuf-devel` requires the exact version of `protobuf`, including its
package revision. If the runtime drops a library path, an installed development
package can prevent a direct runtime upgrade. Keep the exact dependency.

For a manual update with `pkg_add`, use a disposable root or a recoverable
copy. Stop the affected applications. Get the complete signed group from one
catalog and verify the archives and their dependencies before you change the
package database.

1. If the development package is installed, check its reverse dependencies
   with `pkg_info -R` and its full installed name. If other packages require
   it, stop and plan their replacement first.
2. Remove the old development package with `pkg_delete` only when it has no
   consumers. Keep the runtime installed.
3. Install each verified archive from the same catalog in dependency order.
   Use the full path to each archive and a configuration that requires
   signatures from the release trust root. For example, for a manually
   installed package on the test root, run
   `pkg_add -C "$signed_config" -u -U -K /usr/pkg/pkgdb -p /usr/pkg "$archive"`.
   Install the new runtime first. If you removed the development package,
   explicitly install its matching archive next. Then update the affected
   consumers. Preserve their installation flags and reverse dependency checks.
4. Run `pkg_admin check` on the complete group. Check the library paths and
   start the consumers as a regular user with `LD_BIND_NOW=1`.

This sequence changes the database in several steps. Restore the saved root
if the update fails. The procedure does not provide automatic rollback.

## Checks and acceptance boundary

Run these checks with the current native Ruby, CMake and GCC16 tools:

```sh
BMAKE=/absolute/bmake ruby profiles/common-build-tools/tests/protobuf-source.rb \
    EXPORTED_PKGSRC MAKECONF DISTFILES HOST_PROTOC NEW_SOURCE_WORK
BMAKE=/absolute/bmake ruby profiles/common-build-tools/tests/cmake-cross.rb \
    EXPORTED_PKGSRC MAKECONF NEW_CMAKE_WORK
ruby profiles/common-build-tools/tests/abseil-metadata.rb \
    ABSEIL_ARCHIVE TARGET_TOOLCHAIN NATIVE_GXX NEW_ABSEIL_WORK
BMAKE=/absolute/bmake ruby profiles/common-build-tools/tests/protobuf-package-split.rb \
    EXPORTED_PKGSRC MAKECONF PROTOBUF_RELEASE_SOURCE NEW_SPLIT_WORK
```

The target toolchain must use the profile-selected compiler (Clang by default,
GCC16 when that override is selected) and the audited target sysroot. Supply any environment inputs that its toolchain file requires.
The source test needs both pinned probe archive names in `DISTFILES`.
Each helper requires a new output directory and retains commands and diagnostics.
The split check uses actual pkgsrc manifests and labelled staging fixtures.
It checks exact ownership, licenses, native package behavior, dependency roles
and rejection before pruning. It does not compile or register fixture payloads.

The checks cover ordinary protobuf checksum and patch preparation, comparison
of all 3515 release files with the accepted probe, real host generator selection
and rejection cases. Abseil's actual CMake regression preserves all 216 native
pkg-config files byte for byte. The target `absl_stacktrace.pc` uses `-lexecinfo`,
and its static CMake export retains the dependency without the sysroot path.
The nonstandard-library fixture fails configuration. Common-profile checks use
real pkgsrc metadata and compiler-free CMake configuration for AArch64 and
amd64; they do not establish an amd64 compiler or runtime result.

The ordinary AArch64 Abseil configure identifies NetBSD/AArch64 and enables
CMake cross mode with the actual GCC16 compiler. The initial unadapted package
exposed the metadata problem and is not accepted. The repaired nb2 package
passes the normal pkgsrc checks and an independent audit of all 94 ELF libraries
and 220 CMake/pkg-config files. No build-host paths or unresolved providers remain.
All 816 installed SDK entries match that package. Both CMake and pkg-config
consumers link through the registered SDK provider with GCC16. The same two
executables pass on EmberBSD/AArch64 with the normally installed nb2 package:
each returns the known string and three non-null stack frames. The loader uses
the installed Abseil libraries, common GCC16 runtime and base `libexecinfo.so.0`.
No loader-path override is required.

Target acceptance compares all 816 installed files and links with the package,
checks root:wheel ownership, and passes `pkg_admin check`. Normal removal deletes
all package payload paths while preserving the separate protobuf files and
licenses. Reinstallation passes the full payload comparison and both consumers.
The package SHA256 is
`15bceb9f867b9280c148065adaedc3bb5daa0b2b169bb95ea513a24099132706`.
This establishes ordinary Abseil package acceptance, without target memory
instrumentation.

The Protobuf package results below apply only to the recorded archives. They do
not establish acceptance of the current provider.

The recorded `protobuf-36.2nb1` runtime package passes the complete upstream
build, exhaustive stage partition and normal pkgsrc package checks. An independent
audit verifies its five AArch64 shared libraries, five links and two license texts.
Its dependencies resolve to common Abseil, GCC16 and zlib 1.3.2. No build paths
remain in ELF runtime lookup. All twelve entries match after normal SDK installation.
The runtime archive SHA256 is
`2f5beb96c1f0767707ad2ddd55d73741a8d854d8bfe68f75f5f2eeb9fd1c9525`.
The recorded `protobuf-devel-36.2nb1` package also passes the complete upstream
build and normal package checks. Its 341 entries are disjoint from the runtime.
Four generator executables and all 69 UPB archive members use AArch64 ELF64
little-endian objects. Fourteen CMake/pkg-config files contain no build paths.
The SDK archive SHA256 is
`6bb53342f97b6bac446a2aab3cf666b7d9223b95478711c32ff881feb80bac6f`.
All 353 runtime/SDK entries match after normal installation in the development
sysroot. Both public contracts link with GCC16 through these installed providers.
The ordinary runtime package passes fourteen C++ checks and four UPB allocation
failure modes in the AArch64 VM, both before and after normal removal and
reinstallation. All 837 runtime/dependency files and links match their package
archives with root:wheel ownership. Removing protobuf removes its twelve
entries and preserves all 825 dependency entries. All 341 SDK entries stay
absent. Loaded provider hashes match the development sysroot; this is not
target memory analysis.

The [actual KiCad API contract](../../../probes/kicad/application/tests/api/README.md)
generates all fifteen schemas with native protoc, builds `kiapi` and a separate
consumer with GCC16, and runs on the host and target. A target-scoped header
resolves the system `major`/`minor` macro conflict without changing schemas
or the thirty generated files. The full KiCad application remains separate.

The bounded native stack-trace build uses frame pointers and returns four
frames. Its consumer passes strict Memcheck with no errors, live heap blocks
or suppressions. The existing native protobuf graph stays unchanged. Its
optimized Abseil build omits frame pointers and returns zero frames in this
separate stack-trace check; the bounded result does not accept that behavior.

Clang Static Analyzer 19.1.7 reports no diagnostics for five actual compile
commands: target stacktrace before and after repair, native stacktrace, and
the native and target consumer. Cppcheck 2.22.0 cannot complete these commands
with the actual GCC16 headers. Per-command compiler queries resolve its feature
predicate limitations, but its parser then stops in `type_traits` or `array`.
The raw failures remain recorded; this is not a clean Cppcheck result.

The [source probe](../../../probes/kicad/protobuf/README.md) separately records
native memory checks and allocation-failure controls. The ordinary package
checks above use the registered runtime provider. The recipes keep the original
upstream licenses and ownership. Local adaptations and tests are AI-assisted
EmberBSD work; they have not been accepted upstream.
