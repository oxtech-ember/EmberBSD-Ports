# Package scheduling and recovery

The build resolves its logical-CPU capacity through the selected SDK;
`CROSS_BULK_CPUS=N` passes an explicit capacity to that resolver. The automatic worker limit is
the smaller of the selected CPU capacity and the package count in `STATE/order`.
Set `CROSS_BULK_JOBS` to select an explicit limit.
A package starts when every target dependency in `STATE/edges` is done; a
failed, blocked or skipped dependency blocks it; the deepest dependency
chains start first. All running packages share one GNU make jobserver FIFO
with one token per CPU: GNU make, Cargo and Ninja take tokens while they have
work, so the packages still compiling use the CPUs that others leave idle.
BSD make, Boost.Build (B2), an explicit `-j`, `MAKE_JOBS.<PKGPATH>` and `MAKE_JOBS_SAFE=no`
take their tokens when they start. Tools outside the jobserver get
`MAKE_JOBS`, the CPU capacity divided by the worker limit, rounded up. Every link holds
a host link slot (SDK `docs/link-launcher.md`). Explicit `CROSS_BULK_JOBS`
cannot exceed capacity. Cargo 1.100.1 uses the shared FIFO jobserver; Ports
verified its parallel work and token return with an offline build.

Leave `CROSS_BULK_JOBS` unset for the full CPU budget. The startup message
shows the worker limit and its source. A small set of ready nodes can also
limit parallel work.

LLVM, Clang, MLIR and Flang share an additional compiler limit. Before a
build tool starts, Ports reserves 2 GiB for other work and estimates 2 GiB
per job from the available memory. At least one heavy job can run. Linux
also checks cgroup v2 limits. If available memory is unknown, Ports uses
half the physical memory. This estimate limits concurrency, not the memory
of an individual process. Light packages still use the CPU jobserver.

Order reuses its dependency graph when its recorded makefile signatures still
match. It tracks installed versions only for native nodes in that graph, and
`PKG_OPTIONS` only for providers read during dependency queries. Installing an
unrelated package does not invalidate the graph. A changed provider option
invalidates only the affected option input, so unchanged package queries can
reuse their metadata. A new incoming requirement can reopen a native node.
A repeated read of the same query does not invalidate the graph.

Keep the same state directory for a restart. Ports can reuse the list of
work directories if the ordered nodes, host and target settings, provider
options and watched inputs still match. Lock planning shares option queries
by role. The supervisor takes fresh locks every time. The package workers
still check installed packages and archives before they skip a build.
Keep logs outside directories that contain makefiles. New directory entries
can change optional includes.

Order writes native tools as graph nodes `PKGPATH@native`: `TOOL_DEPENDS` and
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
A replacement removes installed files before it adds their successors.
The scheduler serializes replacements. It pauses readers of the affected prefix.
Native-only tools can continue during a target replacement.
A native tool with a target input must wait.
All builds use the native prefix, so native replacement waits for all readers.
`scripts/tests/cross-bulk-exclusive-replace.sh NEW_OUTPUT` checks this.
Every pass checks each done package by its `PKGNAME`. The build keeps the
show-vars answers in `STATE/vars`. At parse time it expands `.MAKE.MAKEFILES`
into a list of files and directories to check. Later queries and the dependency
graph use this list directly. Ports records the device, inode, size, modification time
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
Use `selected-build` for the normal iteration. Packages fetch sources as needed.
A separate `fetch` preloads sources for a saved order. Parallel fetch workers
share the CPU limit. Ports assigns sources with common distfiles to the same worker.
It fetches unclassified sources separately to protect the shared distfile directory.

`scripts/tests/cross-bulk-fetch-present.sh NEW_OUTPUT PKGPATH` checks that
fetch skips a package only when DISTDIR has each distinfo file at its
recorded size. The build still verifies the checksums.
