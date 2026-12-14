# Build Perl and preserve target behavior

Build the complete target package with host tools and target ABI answers.

## Building

Run ordinary `bmake package` in the exported `lang/perl5` directory with the
private MAKECONF. Keep host and target package databases separate. Do not run
the target's ELF interpreter on macOS or replace target answers with host
answers. The target triplet and `osname=netbsd` retain the fork's ABI naming.

## Portability fixes

Configure now executes its C99 and lchown probes through the target runner.
The lchown probe transfers its fixture source as well as its executable.
Architecture hints use the selected target and inspect both supported loader
locations inside the sysroot. They no longer disable shared libperl/dlopen
because macOS lacks the target ELF loader.

The experimental amd64 profile derives its target triplet and configured
Perl architecture from `MACHINE_ARCH=x86_64`. The installed metadata helper
accepts only the actual configured AArch64 or x86_64 threaded NetBSD ABI and
preserves its architecture and feature answers. Separate amd64 package and
runtime acceptance are required; the AArch64 results below do not cover it.

The generated primary makefile is `GNUmakefile`. On case-insensitive macOS,
upstream's removal of lowercase `makefile` otherwise also removes `Makefile`.
The build uses native GNU make and native Perl generators.

Errno generation preprocesses nested headers with public `errno.h` included.
This provides the prerequisite definitions for EmberBSD's private cdefs header;
compiler failure while reading those definitions now fails generation instead
of silently omitting errno constants.

The [metadata converter](../../../../pkgsrc/lang/perl5/files/target-config.pl) runs only
for staging. Installed Config modules describe the native target Clang
(`/usr/pkg/bin/clang`), `/bin/sh`, the target make and normal target tools,
with cross transport and build-host paths removed. All
feature answers and configured ABI macros are preserved. Only tool-name macros
and build identity comments change in the installed copy of `CORE/config.h`.
The original build Config files remain untouched; the header keeps its
cross-build provenance. The converter rejects unknown remaining host paths.
