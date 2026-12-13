# Cross profile validation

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
passes it to [stage retirement](../../../../README.md#package-integration)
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
