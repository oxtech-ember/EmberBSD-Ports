# Shared build directories and ccache

## Shared build directories

Reuse a compatible host prefix. For a new installation, follow the
[SDK installation guide](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/bootstrap-client.md).
Keep native tools separate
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
See [concurrent builds](../../../../docs/concurrent-builds.md) for lock order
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
    --bmake "$sdk/bin/bmake" --sdk-source /absolute/EmberBSD-SDK \
    --work-parent "$work"
```
