# Cross-bulk reuse key

## Reuse key

If a provider file changes during inspection, Ports discards that read and
checks the provider again from the package database. A second change prevents
reuse. A stable cache hit does not read the payload again.

Local archives and the signed catalog use the same key. Ports checks local storage first.
On a miss, Ports asks the SDK to authenticate the signed snapshot and fetch the matching archive.
The final report shows why each source build missed the local and S3 caches.
Find the same reasons in `STATE/reuse-misses`. For example, `key-not-in-catalog`
means the signed snapshot has no matching key. `client-unavailable` means the
selected SDK lacks the release client.
For a provider miss, an optional field such as `tool=example-1.0->example-1.0nb1`
shows a host version change since the last local build of that package.
Ports reads the previous tool names from `PACKAGES/reuse-providers/PKGNAME` only
on a miss. The package key and archive hash must match `reuse-by-name`.
These records explain a miss. They do not authorize reuse.
Ports reads the shared ccache counters before the first source build and at the end of the run.
Concurrent builds can affect these counters. A run that only reuses packages
does not start ccache.

A package is built again only when its reuse key changed. The key has three
parts: the recipe digest, the interfaces of the resolved providers (below) and
the target ABI (`MACHINE_ARCH`, `OPSYS`, `OS_VERSION`, the cross target and
the C++ runtime ABI namespace of a native Darwin build,
`EMBERBSD_NATIVE_CXX_ABI_NAMESPACE`; evaluated variables of the digest). A
target ABI field without a value selects nothing and is not written into the
digest, so a new field keeps the keys of the builds that do not use it. This
section is the one list of its inputs.

Before a package builds, `scripts/cross-bulk-inputs.py` makes its recipe
digest from one bmake query with `EMBERBSD_KEY_QUERY=yes`:

- the evaluated values of the build-relevant variables named in
  `build_input_names` of `scripts/cross-bulk.sh` (package name and path,
  distfiles, patches, options, languages and tools, configure, CMake and Meson
  arguments, make and install environment, targets and directories, compiler
  flags and programs, dependency patterns, the cross context and the native
  toolset selection), and the build options of each dependency;
- the Make statements in the recipe, selected includes and configuration.
  Ignore Make comments, blank lines and job count controls. Preserve
  commands, conditions, escaped data, effective flags and unknown paths.
- the remaining recipe files, distinfo, patches and local files by content.
- shared files outside the recipe that `EMBERBSD_RECIPE_INPUTS` selects.
  List the paths relative to the recipe or use `${_PKGSRCDIR}`.
  The graph and package key read only the named files. Leave this variable
  empty for recipes that use only their own files and parsed Make fragments.
- the prepared target compiler identity and the other selected tools by
  command, content and version.

The export applies the version families and exclusions in `pkgsrc/versions.mk`
before resolving the graph. Changing which other ports are available leaves
the graph input and reuse key of a kept package unchanged. This applies only
to literal selection lists in the exported `EMBERBSD-VERSIONS.MK`. Additional
Make logic makes the whole file significant. A change to a selected recipe,
its effective options or its provider interfaces still changes the key.

The selected host LLVM tool identities are part of this digest. A host LLVM
change invalidates package objects that use those tools.

The digest represents known storage roots by their roles. Keep target
runtime paths, the package name, including its revision, and ABI inputs.
A new library version builds a new library. Compare the provider interface
before rebuilding a consumer. A change to a tool that runs on the build host
can change its output even if its shared library ABI stays the same.

Cross-bulk tries an installed SDK selection, then the local archive and its
key. On the first local miss it obtains the signed public package indexes
from `current` once per run. Leave `CROSS_BULK_TARGET_CHANNEL` unset or set it
to `current`. Other values disable signed target reuse and report
`unsupported-target-channel` in the build summary.
Set `CROSS_BULK_RELEASE_URL` to a trusted HTTPS mirror or to
an empty value for offline work. The default is
`https://emberbsd-pkg.oxteam.me`. Only a matching key can request a signed
archive. The SDK checks signatures, availability, size and SHA256. Ports
checks the package identity and resolved requirements before installation.
If no eligible archive is available the package builds locally.

`STATE/reuse` reports one result per completed node. The summary distinguishes
installed packages, local archives, signed downloads and builds. The package
log explains a source build from the available input and provider records.
A new project can have no previous receipt. See the
[SDK index contract](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/binary-catalog.md#reuse-target-packages-from-another-build).

A fresh stage records its digest in `.cross-bulk-start-inputs` before
package compilation so that an interrupted build can resume at the same
inputs. A successful ordinary build promotes that evidence to
`.cross-bulk-inputs`, which the source-archive record and the shared stages
check before the workdir is retired. Explicit stage-local recovery never
creates a completion record.
The shared LLVM, Qtbase and ICU stages also bind the expanded pair build fields.

Recipe and provider queries ignore pkgsrc’s generated phase makevars. An
interrupted build compares the same inputs it evaluated before configure and
resumes its retained objects when those inputs and the providers still match.
A kept `WRKDIR` (a failed or interrupted build) of another package name is
not reused by a bulk build: it stops with its objects preserved, and only the
owner's explicit scoped recovery (`package-install`) repackages them.
`patch-refresh` and `buildlink-refresh` invalidate the stage records.

pkgsrc supplies the dependency patterns in `.depends` and the installed names
in `.rdepends`. Ports uses the provider interface of each resolved dependency
(`scripts/cross_bulk_provider.py`). The resolver still checks each version requirement.
The same process checks the saved resolution and computes the provider key.
If the selection or package databases changed, Ports asks pkgsrc for a fresh answer.
An actual source build always resolves its dependencies before it starts.

For `tool` and `bootstrap` dependencies, the key uses the installed files of the tool.
It covers programs, modules, configuration, runtime libraries, execute bits and link targets.
Ports computes SHA256 while it checks each registered file. It ignores documentation content.
A version or revision change alone keeps the key. A change to a tool file changes the key.
For example, identical checkperms installations let byacc reuse its archive across a checkperms revision.

For other dependencies, Ports uses the library interface even in a native build.
A library package can also supply a command. Ports checks each file separately.

- an ELF shared object by its SONAME and its exported dynamic symbols with
  their versions, types and bindings and the sizes of exported data;
- a Mach-O dylib by its install name, compatibility version and exported
  symbols;
- an ELF or Mach-O executable by its path. A native build also uses the
  content and execute bits of these programs and scripts with a shebang.
  Execute bits alone do not identify a program. Shared libraries and
  libtool files can also have them;
- public headers (`include/`, `*.h`) by their C tokens: without comments, whitespace
  and the values of object-like version macros (a name with `VERSION` or
  `_VER`, but not `ABI`);
- pkg-config files, libtool archives and CMake files by their statements:
  without comment lines, and without the libtool `current`, `age` and
  `revision`;
- every other file (`*-config` scripts, static libraries, objects, data) by
  its full content and execute bits; documentation (`share/doc`, `man`,
  `info`, `share/gtk-doc`, `share/locale`) not at all;
- symbolic links by their targets.

All roles also include the package base name, the ABI fields of `+BUILD_INFO`
and the install scripts. A change to `PKGPATH` changes the key.

For library interfaces, the provider's own version in file names, link
targets, `PROVIDES` and text is replaced by a token, and so are the minor
numbers of a shared object file name after its major (`libfoo.so.1.2.3` is
`libfoo.so.1`, `libfoo.1.2.3.dylib` is `libfoo.1.dylib`). The SONAME stays.
A version with no dot and fewer than four characters is not replaced.

### Revision-only changes

A library provider that was only rebuilt, or updated without an ABI
change keeps the same consumer keys. A change to a build tool's
identity invalidates the keys of recipes that use it. Static libraries change their
interface with their content. An ABI break must show in the interface: a
SONAME, an exported symbol or data size, or a header statement. Every
registered file must match its recorded checksum. A mismatch is an error.

### Repeat builds

On a prepared export, one controller query selects the SDK and both package
databases. It verifies the native prefix even if the prefix path is unchanged.
The process under the stage locks uses the same settings.

`STATE/vars` keeps local answers for repeat builds. If the evaluated inputs
and file metadata match, Ports reuses the recipe digest. This skips reading
tool binaries and running their version probes for each package. SDK driver
records, bound commands and modules also participate in this check.

For an archive lookup on a keyed export, Ports can reuse the resolved
dependencies. A change to either package directory or a selected registration
requires a new query. A new source build resolves dependencies before compilation.
Set `CROSS_BULK_VARS_CACHE=no` to bypass these local records.

Keep logs and timing files outside the directory that contains `MAKECONF`.
Ports checks that directory for new optional includes. A new file there
can cause another recipe query even when the recipe did not change.

Ports keeps one local record per installation, package base and role in
`PACKAGES/provider-interfaces`. Builds that share this package store can use
the same records across state directories. These records stay out of S3.

Each lookup reads the package registration and checks the installed file
metadata. Ports checks the device, inode, mode, size, modification time and
change time. It checks each parent directory once per scan.
If the record matches, Ports skips reading and hashing the file contents.

On a miss, Ports verifies the files and computes the interface again.
It checks the metadata again before it replaces the record.
Removing the directory only makes the next lookup cold.
Ports still checks the provider interfaces, expected archive digest and runtime requirements on each hit.

`scripts/compare-built-providers.py BEFORE.tgz AFTER.tgz` prints this ABI diff
for two archives of one provider: the changed interface files, added and
removed symbols, removed library names, `consumers` (`keep` or `rebuild`) and
`consumer_revision_bump`. Only a removed or renamed SONAME or install name
bumps the `PKGREVISION` of each consumer (see the revision rule in the
[top README](../../../../README.md)); together with that bump, raise
`BUILDLINK_ABI_DEPENDS` of the provider in its `buildlink3.mk`. Any other ABI
change rebuilds the consumers under their names.

The key is `sha256("cross-bulk-reuse-key-v1", recipe digest, provider key)`.
After a successful build, `PACKAGES/reuse-keys/KEY` records `PKGNAME SHA256`
of the archive; the archive itself stays in `PACKAGES/All`, so the store adds
no copies. Before a package builds, `cross-bulk.sh` computes its key from the
current recipe and the providers pkgsrc resolves now. It reuses the archive
when the record exists, names the same package and the archive has that
SHA256, and the selected `pkg_info` finds the current runtime requirements in
the archive. An install also compares the registration and replaces a stale one. Any
state directory reuses the store. An archive with other bytes is never
trusted: the package is built again. `STATE/done` retains the public package
path, full name and SHA256; `STATE/source-inputs` keeps the producer receipt
of a shared stage (below).

Ports saves the verified SHA256 of each local archive in `PACKAGES/archive-digests`.
Keep this directory under the same access controls as `PACKAGES/reuse-keys`.
Ports reuses the digest only when it matches the key record and the file
has the same device, inode, mode, size, modification time and change time.
A changed file or a missing or damaged record makes Ports hash the archive again.
Deleting these local records has no effect on signed downloads or publication.

Use `selected-build` to install the requested packages and their dependencies.
It also installs a verified archive on a cache hit. With `STATE/order` as the
input list it uses the saved graph. A separate roots file starts dependency planning.
Use `build` to make archives from the saved order. It installs prerequisites
that other nodes need, and leaves the final packages out of the installation.
An existing installation of a final package remains unchanged.
Both commands use the same verified archives.
When a later order needs a saved archive, pkgsrc installs it with `real-package-install`.
When the
sysroot holds another version of the package, the verified archive replaces it
(pkgsrc `replace-names` and `replace-destdir`, `pkg_add -U`), alone like every
replace; nothing is built.

Ports owns the cache lookup and installation flow. It resolves the selected
package and runtime requirements before accepting a cached archive. The SDK
verifies the authenticated release metadata, archive size and SHA256. Ports
then checks package identity and runtime requirements before installation.
A missing or invalid record is a cache miss; the package recipe remains the
source of truth.
Because host paths (the host prefix, the cross tools and their paths) are
evaluated variables, hosts share keys only with the same layout.
For split packages the dependency query uses the packaging role that produced
the archive. A shared devel archive also binds the source producer's full
package name, archive SHA256, recipe and resolved providers. A later pass can
validate the devel archive after normal stage cleanup when that same source
producer verifies. A signed binary selection provides no local stage evidence.
If a retained consumer has no record of its nonempty resolved provider list,
the first pass preserves the objects. Preserve any required copy, then run
the selected pkgsrc recipe’s scoped `clean` target and the ordinary bulk build.
It compiles this consumer with current providers and writes both records.
A package-install from existing objects cannot establish how they were compiled.
Authenticated binary selections use exact package-name checks. A selected
ready binary consumes no compile slots. Among ready source
nodes, ties in remaining downstream chain length follow the original order.

The stage-local metadata path runs the install step of the package again. A Meson
install (`ninja install`) rebuilds outputs that are older than their inputs.
When the depends step installed newer dependency or tool packages (a newer
code generator, Python or library), Ninja compiles the affected objects
again, although the digest is the same. CMake builds skip this rebuild
(`CMAKE_SKIP_INSTALL_ALL_DEPENDENCY`).

After a manual edit in a `WRKDIR`, remove its `.cross-bulk-inputs`,
`.cross-bulk-start-inputs` and `.cross-bulk-providers`.

To see the decision for a kept `WRKDIR` without changing it, run:

```sh
python3 scripts/cross-bulk-workdir.py --explain WRKDIR PKGBASE \
    PKGVERSION_NOREV PKGNAME [DIGEST]
```

The JSON (`ports-workdir-explanation-v1`) names the `decision` (`fresh`,
`same`, `pre-extract`, `incompatible` or `preserve-and-stop`), the `reason`, the
latest phase cookie and its package name, whether the record exists and
matches `DIGEST`, the handling of the record (`inputs_record`: `write`,
`same` or `unchanged`) and the next step. It exits 0 whenever it
reports a decision, also for `preserve-and-stop`. A revision change reports
`preserve-and-stop`. The bulk build still checks the dependency lists after a
`same` decision; `--explain` does not.

`python3 scripts/tests/test_cross_bulk_inputs.py` checks the digest.
Set `EMBERBSD_BMAKE=/absolute/bmake` to run its real `.PARSEDIR`
relocation check. Otherwise it uses `bmake` from `PATH` or skips that check.
`scripts/tests/test_cross_bulk_inputs_export.py` checks real recipes (Python,
Mesa, Qtbase, LMDB) in a scratch export that `CROSS_BULK_TEST_PKGSRC` and
`CROSS_BULK_TEST_MAKECONF` name; the test edits recipe files and restores them.
`python3 scripts/tests/test_cross_bulk_workdir.py` checks the `WRKDIR`
decisions. `scripts/tests/cross-bulk-kept-workdir.sh NEW_OUTPUT` checks that a
revision change compiles both roles again, and that a kept `WRKDIR` resumes,
stops on a revision change and accepts stage-local recovery without a record.
