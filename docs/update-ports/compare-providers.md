# Compare completed provider packages

Run `python3 scripts/compare-built-providers.py BEFORE.tgz AFTER.tgz` on
two local source-build archives to identify which installed inputs changed.
The comparison streams the archives without unpacking or running any files.
It checks regular-file bytes, modes, ownership, symlinks, installation
controls and the same provider interface used for retained objects. The
supported case is a pkgsrc target shared-library package at a single prefix.
An unknown format or installation hook leaves compatibility unqualified.

`changed_files` distinguishes a change to a generator or a static archive
from one confined to package administration data. `abi` is the ABI diff that
decides consumer rebuilds and revision bumps; see
[the reuse key](../../profiles/common-build-tools/cross/docs/reuse-key.md#reuse-key). A result of
`same_provider_inputs` still requires the consumer's version constraints to
match and the ordinary producer state to refer to the actual archive.
Distributing archives uses the signed release path.

The exporter asks bmake for expanded dependency variables and loaded makefiles.
It requires native `-dg1` variable inventory output. It queries the listed
`FILESDIR.*` variables with `-V` to resolve shared copied-source trees.
Inventory failures omit the debug dump because it can contain private values.
It passes `PKGNAME_REQD` during dependency evaluation and uses native
`pkg_admin pmatch` to check each selected package. It does not parse Makefiles
or implement a package version solver. All configured dependency kinds are
included by default, including test dependencies and indirect dependencies.

For cycle diagnosis, `--diagnostic-graph PATH` writes the evaluated raw graph
only when SDK graph locking fails. Keep this separate scratch output distinct
from the accepted graph and test-requirements paths.

A host tool that links probes for a target can declare
`EMBERBSD_TARGET_BUILD_DEPENDS` with the usual `pattern:../../category/package`
syntax. The build order and the build graph select the target sysroot for these
packages. Use `TOOL_DEPENDS` for the compiler that runs on the host.
For example, cross-libtool-fortran needs host Flang and target Flang-RT to
configure its Fortran tags. The profile selects `bin/flang` from `TOOLBASE`.
Set `EMBERBSD_FLANG` to select an explicit SDK driver.

pkgsrc installs `TEST_DEPENDS` through its separate `test-depends` stage.
This can create a cycle if all stages share one graph: Perl builds with GNU
make, while GNU make tests with Perl. For a build plan, explicitly select
`--dependency-phase build --test-requirements-output pending-tests.json`.
Build, bootstrap, tool, runtime and indirect dependencies remain in the graph.
Real build cycles still fail. The phase is part of provenance and shared input
keys, so a build-phase receipt cannot qualify an all-phase plan.

The mandatory `ports-test-requirements-v1` inventory records the graph file's
SHA256 and each pending test dependency's owner, host/target role, package path
and native pattern. It is an inventory, not a resolved test closure or a test
result. Test-only package constraints are not evaluated by the build graph.
Export their separate build closures in the recorded roles with the same
configuration. Then run native pkgsrc `test-depends` to validate and install
those dependencies before the selected upstream tests. Cross tests still need
their documented target runner. Keep the inventory pending until those tests
have real evidence. A successful build does not accept them.

For binary distribution, `--dependency-phase runtime` visits only `DEPENDS`
and `INDIRECT_DEPENDS`. It does not query build, bootstrap, tool or test providers
and does not require a pending-test inventory. The phase is part of graph input
identity. Use it for already produced packages, not as a source-build plan.
The SDK [binary catalog producer](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/binary-catalog.md)
consumes this graph, checks native package dependencies with pkg_tools, signs
packages and creates pkg_summary from the signed bytes. Clients receive the
resolved catalog rather than running bmake or maintaining another resolver.

Both output paths must be new and distinct. Publication uses two exclusive
writes, not a multi-file transaction. A failed second write can leave an orphan
inventory; use it only with the graph whose hash it records.

Cross routing follows `mk/pkgformat/pkg/depends.mk`: bootstrap and tool edges
select native packages and receive the parent's `CROSSTARGETSETTINGS`. Build,
runtime, and test edges retain the parent's cross mode. The test routing follows
the installer implementation, which differs from the comment in
`mk/depends/bsd.depends.mk`. Recursive package environment assignments are
retained, with PATH restored to `_PATH_ORIG` as in the native installer.

IDs distinguish `target:category/package` and `host:category/package`.
An explicit target context adds a deterministic `@hash` suffix to a host ID.
This preserves host generator variants. It does not provide separate installation
prefixes or make those variants safe to install together. Existing producers
remain responsible for output paths and package installation conflicts.

The input hash covers effective query environments, target settings, required
package patterns, evaluated metadata, loaded makefiles, package files,
`PATCHDIR`, `FILESDIR`, additional `FILESDIR.*` trees, `DISTINFO_FILE`,
`PLIST_SRC`, and the package's subtree
under `LOCALPATCHES`. A copied-source change updates its consumers' input hashes
without adding package dependency edges. External paths stay out of graph output. Configuration,
bmake, pkg_admin, the exporter, and its restricted environment are shared inputs.
Private values can affect hashes without being printed in the graph.

Missing packages, unmatched patterns, conflicting contexts, cycles, and pkgsrc
skip/failure reasons stop export. An existing GCC16 provider placeholder can
report `Import the repaired target GCC16 package and metadata before building
consumers`. Complete that documented preparation before exporting its closure.
The exporter does not bypass this prerequisite or import a compiler itself.
