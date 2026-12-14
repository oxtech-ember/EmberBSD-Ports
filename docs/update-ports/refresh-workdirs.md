# Refresh retained package work directories

Use scoped refresh operations to preserve compatible objects and recover affected stages.

## Refresh configuration metadata

When a retained package has the same identity but its resolved dependency
metadata changes, ordinary bulk builds stop that job and preserve its WRKDIR,
objects, phase cookies and previous dependency metadata. The worker log records
the old/new dependency diff before temporary query outputs are removed.
Dependency names and roles alone do not establish object compatibility. For a known compatible
tool, documentation or packaging change, use the existing scoped `package` /
`package-install` or reconfigure path described below. Incompatible ABI or
compiler changes require rebuilding the affected objects; the dependency
check does not silently accept them or clean the whole stage.

Selecting a package for a source build does not establish that its retained
objects are incompatible. A change of `nbN` alone preserves the work directory
and stops for the scoped recovery described here; it does not authorize a clean.

The explicit stage-local `package` and `package-install` commands also compare
retained dependency metadata with the current resolution. A change refreshes
only dependency and package metadata through `depends-clean` and `_package-clean`,
even when the package name is unchanged. Build/install cookies and compiled
objects remain intact, and the package records current `@blddep` names. A failed
dependency query stops before cleanup or packaging and preserves the old stage.
Choosing this scoped recovery path does not establish ABI compatibility.

When a selected package's provider configuration changes, `invalidate-makevars`
removes that work directory's cached phase variables, without removing source,
objects or phase cookies. It does not itself reconfigure or rebuild. For a
provider changing from builtin to pkgsrc, `refresh-empty-buildlink-<provider>`
rebuilds its links only if the previous buildlink cookie is empty; it refuses
a nonempty or invalid cookie. Run these explicit targets without another
writer in the same work directory. Then use `bmake reconfigure` followed by
`bmake build`: reconfigure runs the normal barrier and preserves source and
compatible objects while resetting the build phase. Packages with `NO_CONFIGURE`
keep their existing configure behavior. Meson setup reconfigures an existing
valid build directory in place.

For generated documentation or assets, rerun the generator or its incremental
build target, retaining the compiled inputs. Ninja's `-t clean <target>`
recursively removes outputs of that target's dependencies: cleaning a
documentation target can also delete library objects and linked binaries.
When an output must be regenerated explicitly, remove only the identified
generated output, not its dependency closure.

For a new patch set with changed recipe configuration, use `patch-refresh`
with `CROSS_BULK_PATCH_REFRESH_RECONFIGURE=yes` and
`CROSS_BULK_PATCH_REFRESH_PREVIOUS_RECIPE=/absolute/previous/recipe`.
This explicit mode accepts new local includes and configure hooks. It verifies
the source preimages and invalidates configuration while retaining
objects. The source can be a real subdirectory of the unpacked distribution.
The old and new patch series use independent copies of one verified extraction.
The LLVM recipe replays its unchanged compiler-rt profile patch on both private trees.
Refresh rejects changes to the source archive, toolchain, ABI and compiler flags. It clears the accepted old dependency/package metadata and advances
existing compatible phase identities to the current package revision, without
creating a configure/build completion cookie. Identity-only updates retain
phase timestamps so make does not reapply already verified patches.
Then resume the ordinary SDK install/bulk build, or `package` / `package-install`,
to run normal configuration and incremental compilation. Without this selector, new includes remain
restricted to revision metadata with unchanged build inputs and commands.

An unfinished first build has no installed package metadata. With the explicit
previous-recipe selector, refresh replays the applied patches listed in the
existing `.patch_done` cookie, including an empty cookie, against the verified
archive. The cookie must be an ordered subset of the previous recipe's complete
patch inventory. Both recipes' archive checksums and complete patch inventories
are validated. The replay extracts the full endpoint set for both patch
inventories, including header spellings and `.orig` backup paths, plus inputs
named by `SUBST_FILES.*` and `REPLACE_FILES.*`. Unrelated archive members are
not extracted; a root-level `SUBST` or interpreter-replacement glob requires
full archive scope. All old/current patch targets, including unchanged targets
and expected absent files, must match the old replay before any live source
write. Then refresh applies the complete current series, preserving unchanged
source and object timestamps. No package database entry is created. Without a
previous recipe, ordinary refresh still requires valid installed provenance.

For already applied substitutions, set
`CROSS_BULK_PATCH_REFRESH_EXISTING_SUBST='fix-paths wx-rpath'` with the previous
recipe selector. The helper accepts repeated `--refresh-subst CLASS` arguments.
Selected classes replay in pkgsrc's lexical class order, regardless of argument
order, and retain their individual cookies. Multiple selected classes must share
one supported stage; mixed stages are refused. Unselected substitutions retain
their existing source-intersection checks.

Candidate replay follows pkgsrc stage order: `SUBST_STAGE=pre-configure` runs
before the `replace-interpreter` configure hook; for `do-configure-pre-hook`,
bmake runs the already-declared interpreter prerequisite before a later SUBST
prerequisite. The transaction journal stores the selected interpreter replay
state, so an ordinary retry can reproduce those rewrites after `configure-clean`
removes the configure cookie.
For GNU-configured packages, the same completed-configure evidence also replays
only `configure-scripts-override` and `configure-scripts-osdep`, before interpreter
replacement. Their selected framework definitions and script selectors must agree
between recipes. Other configure prerequisites, including autoreconf, are not run.
The common override recognizes the exact existing two-line `--recheck` guard and
leaves an unchanged script's bytes, mode and timestamp intact on repeat configure.
Unrelated live edits still fail the transaction's exact preimage comparison.

For an explicitly failed source stage whose saved `.patch_done` cookie is an
ordered subset of the selected previous recipe's complete patch inventory, use
`CROSS_BULK_PATCH_REFRESH_RECOVER_APPLIED_PATCHES=yes` together with the
previous-recipe selector. That recipe describes the prepared source, which may
be newer than the installed package when configuration or compilation failed.
This recovery replays exactly the cookie's applied patches as the live preimage,
verifies both recipes' complete patch checksums and archive checksums, and
applies the complete current patch set transactionally. Every
changed live file must match that replay before any write; an unrelated or
modified preimage is refused. Ordinary refresh keeps its full previous-recipe
replay and stale-cookie checks.

Ordinary native and target builds use the same configuration preservation path
as scoped `package` and `package-install`, after the existing workdir identity
and dependency checks. Changed `USE_TOOLS` entries refresh their wrappers before
configure; this also updates aliases such as `make` when a recipe adds `gmake`.
Removed tools are compared with their previous factory output before removal;
aliases retained by a current tool are updated, and interrupted changes can resume.
Unchanged generated configure inputs retain their timestamps. This path adds
newly missing pkgsrc buildlink providers. The existing factory
creates their links under the stage lock. Existing provider cookies and compiled
objects remain intact. Interrupted additions can be retried. This refresh path
does not support new or changed libtool `.la` outputs.
