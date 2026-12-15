# Export a selected Ports dependency graph

Use the SDK graph exporter to record selected native and target package inputs.

## Export the selected closure

Prepare pkgsrc with the [Ports exporter](../pkgsrc-export.md).
Use its complete native/cross MAKECONF and files identifying the selected
toolchain and base inputs. Clang/LLVM is the default SDK toolchain; select GCC
explicitly when the platform profile requires it. Keep source files and
configuration stable during inspection.
`--revision` is caller-declared provenance, not proof of a clean checkout.
For a sysroot installed by the SDK, pass its `.ember-sdk-artifact.json` to
`--base-input`. This receipt identifies the target and the installed archive.
For a locally imported sysroot, use its `.prebuild-sdk-import.json` receipt.
Select packages with `--root`. A change to the base input marks every package
in the candidate graph as affected.
The exporter hashes the supplied files. The caller verifies that they identify
the selected toolchain and base.

```sh
python3 scripts/export-build-graph.py \
  --sdk-source /absolute/EmberBSD-SDK \
  --pkgsrc /absolute/prepared-pkgsrc \
  --makeconf /absolute/cross.mk.conf \
  --bmake /absolute/host/bin/bmake \
  --pkg-admin /absolute/host/sbin/pkg_admin \
  --target aarch64 --triplet aarch64--netbsd \
  --toolchain-input /absolute/selected-toolchain-input.json \
  --base-input /absolute/sysroot/.ember-sdk-artifact.json \
  --revision ports-commit-id \
  --root security/openssl --root www/curl \
  --output candidate-graph.json
```

The default mode is `cross`. Use `--mode native` and the evaluated host triplet
for a native source graph. `--target` must match evaluated `MACHINE_ARCH`;
the SDK name `amd64` also accepts pkgsrc's `x86_64`. Repeat `--shared-input NAME=FILE` to bind additional
prepared input receipts. Output creation is exclusive. Each metadata subprocess
has a timeout; `--max-nodes` bounds the selected closure.
The exporter defaults to the SDK's available CPU count for concurrent bmake
metadata queries. It uses the SDK jobserver API to reserve currently available
slots from an inherited MAKEFLAGS jobserver. An inherited serial make or an
unavailable jobserver limits the exporter to one query at a time. Pass
`--jobs N` to set a smaller or explicit query limit; `--jobs 1` keeps the
serial path. This option does not schedule package builds or change graph
contents. If a parallel bmake inventory command fails or a metadata query times
out, the exporter retries that query once after the other queries finish.
A persistent inventory error reports the package, role, and exit status.
Completed queries keep their results. For a shared pkgsrc export, pass
the revision from its receipt. To use the same keyed export after a change
outside its inputs, pass the full Ports HEAD as `--revision`. Supply `--git`
and `--export-patch` with the absolute paths to Git and the original patch tool.
The exporter verifies HEAD, the fingerprint of the committed inputs and the
shared receipt. The receipt keeps the original commit. Package input keys
cover only selected recipes and their effective metadata.

The graph exporter and cross-bulk input key use the shared
`scripts/cross_build_paths.py` normalizer and path variable names.
The exporter normalizes declared storage paths such as `WRKOBJDIR`,
`PACKAGES`, `DISTDIR`, `EMBERBSD_BUILD_ROOT` and `EMBERBSD_CACHE_ROOT`.
The default object directory and a literal absolute `WRKOBJDIR` in
`MAKECONF` share package keys. Expressions and recipe rules stay in the key.
It recognizes the selected SDK source, host prefix, cross tools, sysroot
and Make configuration files. It also treats the directory containing the
selected `MAKECONF` as a declared root for loaded sibling makefiles. The
exact `MAKECONF` file keeps its more specific token. Both roots use the
resolved directory so symlinked checkouts retain the same keys.
The digest includes effective settings. A comment in an included file
leaves the key unchanged.

Known roots use their longest matching path. Other external makefiles retain
their absolute path identity and content hash. The input key names an unknown
external path by the first 16 hexadecimal digits of its SHA256.
The graph exporter records only ambient `PATH` entries under declared roots
or beside its selected `bmake` and `pkg_admin`. Ambient entries such as a
developer's Homebrew directory do not identify the graph. A recursive path
selected by pkgsrc remains an input because it selects build tools. Inherited
`HOME` and `TMPDIR` locations do not identify a developer's build. Explicit
recipe inputs retain their meaning.

Makefile comments, blank lines, `MAKE_JOBS` and `.MAKEFLAGS` job counts
do not change package keys. The key keeps `MAKE_JOBS_SAFE`, compiler
versions, target ABI, flags, options, unknown paths and patch contents.

With a prepared SDK Clang binding, the exporter reuses the version reported by
the selected target driver within one graph run. A different driver uses its own
probe. Each target node records its observed compiler version. An extra
consumer of the same compiler does not change the shared version set.
If the binding or compiler changes during the run, repeat the export.

Pass an early MAKECONF policy input as a repeatable `--make-variable NAME=VALUE`
option, for example `--make-variable EMBERBSD_DARWIN_BOOTSTRAP=yes`. The
assignment is passed to every bmake metadata query, including recursive and
pattern checks, and is recorded in graph provenance and shared input hashes.
This accepts scalar assignments only; it does not accept make targets or flags.
`MAKECONF`, `USE_CROSS_COMPILE`, and target-routing variables remain controlled
by the exporter.

Host-only metadata uses repeatable `--native-make-variable NAME=VALUE`. It has
the same scalar, reserved-name, and duplicate checks, and a name cannot also be
a global `--make-variable`. The assignment is added only to native role queries
(`USE_CROSS_COMPILE=no`), including tool dependencies and the native packages
those tools depend on. Target queries do not receive it. It is absent from the
global `make-variables` digest and from target node hashes. Provenance records
it as `native make variables`, and `shared_inputs` records
`native-make-variables` only when at least one assignment is present.

On Darwin, native `lang/compiler-rt` rejects a metadata query unless
`OSX_SDK_PATH` and `EMBERBSD_DARWIN_SDK_VERSION` are both set. A selected host
prefix `mk.conf` can already provide `OSX_SDK_PATH`. Pass the SDK version with
`--native-make-variable`; do not pass it with global `--make-variable`, because
that stamps Darwin SDK metadata onto NetBSD target queries. The compiler-rt
guard does not read `MACOSX_DEPLOYMENT_TARGET`, and the graph does not
synthesize one. Read `sdk_version` from the selected SDK with the SDK reader
`scripts/darwin-sdk.py --macos-sdk <absolute SDK> --xcode-version-plist
<absolute Xcode Contents/version.plist>`. Do not derive the version from the
SDK directory name, the host ABI, or `xcrun`. The frozen recipe tree,
MAKECONF, and `--revision` stay the sources that were built. A newer exporter
may query that frozen tree without adding its implementation digest to every
package input key.

`--host-current` checks installed host tools in the package database selected by
that same frozen MAKECONF. It is explicit: without the flag the closure is
unchanged. The exporter runs four `bmake -C pkgtools/pkg_install show-var`
queries, each with `MAKECONF=` set to the selected file. The first reads
`EMBERBSD_NATIVE_TOOLSET_VERIFIED` and does not pass `USE_CROSS_COMPILE`. The
next two pass that verified value and `USE_CROSS_COMPILE=no` and read
`PKG_INFO` and `_HOST_PKG_DBDIR`. The fourth passes the verified value without
`USE_CROSS_COMPILE=no` and reads the target `_PKG_DBDIR`. This is the same
selection `scripts/cross-bulk.sh` uses when `MAKECONF` is already exported.

`PKG_INFO` must be an absolute executable with one absolute `-K` directory.
That directory must resolve to the host database and must not resolve to the
target database. After this check, the graph records the executable digest,
other arguments and selected providers. Moving the tool and its database
does not invalidate unrelated nodes. The host metadata query reads `PKGBASE` and `PKGNAME` in the
same bmake invocation. The exporter reuses each pattern and name comparison
within this export. When `PKGNAME` matches `PKGBASE-[0-9]*`, it runs
`pkg_info -e 'PKGBASE>=suffix'`; otherwise it runs `pkg_info -e PKGBASE`. Exit
0 identifies matching installed names, 1 means no match, and other statuses
fail the export. A single installed provider may supply this node if its name
also satisfies every incoming pkgsrc requirement. A stricter constraint found
later in the walk reopens the host node's source dependencies.
A current host node keeps only its `DEPENDS`
edges. Build, tool, bootstrap, and indirect dependencies are not queried. In
the build phase its `TEST_DEPENDS` remain in the test-requirements inventory
and are not queried or turned into edges. Target nodes are not asked.

The exporter reads registered package names with `pkg_info -e '*'` before
and after the walk. It rejects a concurrent registry change. Each reused host node binds its selected provider
name. Installing an unrelated host package between exports preserves its key.
This records package selection. The producer still verifies build tool and artifact
identity before reusing objects when a file can change under the same package name.
The shared context records the selected pkg_info command and its implementation.
Each edge carries the sorted pkgsrc patterns evaluated for that consumer.
Provenance includes `host current package database`.

[Compare completed provider packages](compare-providers.md).

## Graph checks

Run the exporter tests when the graph contract changes.

```sh
EMBERBSD_SDK_SOURCE=/absolute/EmberBSD-SDK \
  "$HOST_PREFIX/bin/python3.15" scripts/tests/test_export_build_graph.py
```

These tests cover role selection, native constraints, shared includes, patches,
input pins, cycles and traversal bounds. A metadata check cannot establish
package build success or target execution.

The exporter evaluates the selected pkgsrc configuration. Use a trusted
prepared tree because parsing makefiles can run probes. Multi-version pbulk
combinations and alternate providers are outside this graph. Supply explicit
producer receipts for host tools that pkgsrc metadata does not describe.

For a native tool dependency, test that the generator stays on the host.
The `textproc/ebook-tools` regression checks CMake selection and target
library dependencies before and after the recipe patch.

```sh
"$HOST_PREFIX/bin/python3.15" profiles/common-build-tools/tests/ebook-tools-cmake.py \
  --pkgsrc /absolute/baseline-pkgsrc --makeconf /absolute/cross.mk.conf \
  --bmake /absolute/host/bin/bmake --work /absolute/new-check-directory
```
