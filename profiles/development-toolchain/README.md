# Development toolchains

This profile supplies GCC toolchains and their runtime packages for EmberBSD.
Clang from the shared Ports prefix is the default compiler. Select GCC only
when a platform or task requires it. Compiler family selection does not change
the target ABI or C++ runtime. The
[native development profile](../common-build-tools/development-defaults.md)
defines the host family selection and rollback contract.

## Choose a toolchain

- [Native GCC on Darwin](gcc-darwin-host.md) builds host tools on macOS.
- [Native GCC bootstrap on NetBSD](netbsd-bootstrap.md) prepares the first
  compiler and its prerequisite packages.
- [GCC cross compiler](cross/README.md) builds EmberBSD applications for
  AArch64 or amd64 from macOS.
- [Freestanding firmware compiler](cross/firmware.md) builds Cortex-M4
  firmware objects without a userland sysroot.
- [GCC runtime packages](runtime/README.md) provide target runtime libraries
  separately from compiler tools.
- [Fortran runtime](runtime/fortran.md) documents the runtime-only Fortran
  package and its host build tools.
- [Native GCC validation](native-validation.md) records the installed compiler
  checks and their limits. The [GDB package](gdb/README.md) supplies the native
  debugger used with these toolchains.

## Shared package inputs

Prepare one [shared pkgsrc export](../../docs/pkgsrc-export.md) for the host.
Keep native and target build tools separate. The SDK owns workspace setup and
tool selection. This profile owns compiler recipes, runtime recipes and their
portability changes.

Read [compiler prerequisites](prerequisites.md) before changing the initial
native GCC dependency closure. Read [cross TLS](cross-tls.md),
[cross math](cross-math.md) and [runtime compatibility](runtime/README.md)
when changing the C++ runtime contract.
The [GNU sed portability fix](gsed.md) and [C++ modules repair](modules-portability.md)
document compiler-test dependencies and package-specific source changes.

## Validation boundaries

Check host compilation, package installation and target execution separately.
Compiler checks do not establish a complete OS image, application migration or
hardware support. Follow the acceptance scope in the applicable toolchain
guide and the SDK [target acceptance procedure](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/target-acceptance.md).
