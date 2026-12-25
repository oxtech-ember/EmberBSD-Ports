# pkgsrc export and shared build tree

EmberBSD Ports pins upstream pkgsrc as a submodule and adds maintained local
recipes. Use pkgsrc for recipe evaluation, dependency handling and package
creation. Keep source acquisition and exported trees separate from build
objects, package output and installed prefixes.

## Recipes and export inputs

Local recipes use standard `Makefile`, `distinfo`, `DESCR` and `PLIST` files
under `pkgsrc/`. A local recipe may replace an upstream recipe only when
`pkgsrc/replaces` names its path. Each line names one path.

`pkgsrc/defaults.mk.conf` defines shared defaults. `pkgsrc/versions.mk`
selects the kept version for each versioned family. Update its related version
knobs and consumers with the selected recipe. The export rejects duplicate
providers, missing kept versions, stale version references and shared libraries
installed by multiple packages. Use the version checks in
`profiles/common-build-tools/tests/` when changing this policy.

`pkgsrc/export.conf` lists the remaining export inputs in order. Export stages
are keyed by the pinned pkgsrc gitlink, committed overlay inputs and patch tool.
The exporter refuses uncommitted or untracked inputs instead of assigning them
a stale key. The following records define the export.

- `recipe SOURCE PKGPATH` copies a complete recipe from a profile.
- `patch FILE` applies an infrastructure patch with zero fuzz and no backups.
- `git-apply FILE MANIFEST` applies a binary patch after its SHA256 check.
- `recipe-patch FILE PKGPATH NAME` adds a recipe patch and updates `distinfo`.
- `file SOURCE DEST` copies a configuration file or helper into the export.

Keep patch attribution, license data, upstream URLs and checksums with the
recipe. Use the patch implementation named by the selected export stage. Reuse
these patches in dependent projects.

## Prepare or reuse one export

Initialize the pinned submodule and prepare a shared stage from the Ports
checkout. Source preparation needs a control Python, Git and patch. It does not
compile code or require an installed compiler.

```sh
git submodule update --init --depth 1 upstream/pkgsrc
python3 -B scripts/pkgsrc-export-stage.py prepare /absolute/stages \
    --sdk-source /absolute/EmberBSD-SDK \
    --git /absolute/git --patch /absolute/patch
```

The command prints the stage directory. Its `pkgsrc` child is the exported
tree. Pass the stage to tools that accept `--pkgsrc-export`. Use the `pkgsrc`
child only for direct recipe queries. Prepare one stage root per host and reuse
it across Ports tasks. The stage is immutable and keyed by its source inputs.
When committed recipe inputs change, prepare the new stage and switch consumers
to it.

Build objects, distfiles, package archives, package databases and installed
prefixes live outside the export. A reader holds the stage's shared lock while
using it. A writer can retire an old stage only after its consumers switch and
the lock is free. Use `retire` for one old stage or `prune` to remove inactive
stages. Both commands validate the stage receipt and report busy paths. `prune --dry-run` lists the current stage, estimated removable stages and active readers without creating lock files or changing the export root. Its size estimate is advisory; `prune` repeats the lock check before removal.

```sh
python3 scripts/pkgsrc-export-stage.py retire CURRENT PREVIOUS
python3 scripts/pkgsrc-export-stage.py prune ROOT \
    --sdk-source SDK --git GIT --patch PATCH
python3 scripts/pkgsrc-export-stage.py prune ROOT --dry-run \
    --sdk-source SDK --git GIT --patch PATCH
```

Use absolute paths for selected tools and workspace roots. Keep workspace
paths out of the exported recipe tree. Builds must work on case-insensitive
host file systems, including the default macOS file system.

## Switch a shared export

The stage fingerprints committed recipe inputs and their checkout permissions.
Git tree IDs omit most permission bits. The exporter preserves these bits for
recipe files and directories. The version 2 fingerprint includes the modes of
tracked inputs, their directories within each selected tree and the targets
of recipe links. Checkouts with different input modes select different stages.
The controller checks these modes again under the lock before reuse.
The receipt checks still apply.
The stage refuses modified, untracked or ignored export inputs.
Keep one stage root per host and use its
current `ROOT/FINGERPRINT/pkgsrc` for every project and package task. The
standalone `prepare-pkgsrc.py` exporter creates another full tree.
Use the shared stage for local changes. Commit the changed export inputs
locally to test them before you push. The stage checks only the paths used
by the exporter. Unrelated edits leave the fingerprint unchanged.

On reuse, the controller selects the key once. It checks the worktree
after it acquires the stage lock. The reader checks the receipt and the
upstream revision. It can skip the content inventory when the recorded
files, directories, link targets and patch tool have the same metadata.
This check includes file identity, mode, size, modification and change times.
Use a local file system that records changes to file and directory metadata.
The optional `.verified-<fingerprint>` file sits beside the stage.
A missing or stale file triggers a full check. Retirement removes the file.

After committing changed recipe inputs, prepare the next fingerprint in the
same shared root. Switch every consumer to the new stage. Keep compatible
cross-bulk state, object roots and package outputs so the controller can reuse
unchanged work. Retire the previous stage only after all consumers switched and
a successful build verifies the new stage.

```sh
CROSS_BULK_RETIRE_STAGE=/absolute/stages/PREVIOUS \
    scripts/cross-bulk.sh selected-build /absolute/package-roots /absolute/state
```

The controller removes only that previous fingerprint after a successful
`build` or `selected-build`. If no build is needed, use
`scripts/pkgsrc-export-stage.py retire CURRENT PREVIOUS` after switching all
consumers. The command takes sibling fingerprint paths under the shared root,
retains a busy stage and accepts a retry after removal. `prune` removes other
inactive stages for the current fingerprint. It retains any stage with a
reader lock.

## Export and dependency checks

The exporter checks each recipe before publication: a `Makefile` exists,
patches match `distinfo`, patches are declared, links stay inside the
repository, and replacements exist in both trees. `WRKOBJDIR` may use any
local file system.

Before a full bulk build, check dependency patterns against providers in the
export. The default checks every package. `--root PKGPATH` limits the query to
one root and its dependency closure.

```sh
python3 scripts/check-export-depends.py \
    --pkgsrc /absolute/stage/pkgsrc \
    --makeconf /absolute/private-mk.conf \
    --bmake /absolute/host-prefix/bin/bmake \
    --pkg-admin /absolute/host-prefix/sbin/pkg_admin \
    --work /absolute/new-check
```

The check uses an empty package database so installed packages cannot hide a
missing provider. It evaluates build, tool, test, bootstrap and runtime
dependencies, including buildlink API patterns. A missing provider, unsatisfied
pattern or failed query exits nonzero. The result lists rejected recipes with
`PKG_FAIL_REASON` or `PKG_SKIP_REASON`. Inspect those against the selected
profile before building.

Run a package update through the
[update workflow](update-ports.md). It evaluates selected package metadata,
updates only the affected dependency closure, and keeps producer/build
acceptance separate from metadata validation.

## Prepared source checks

Each recipe query batch checks the pkgsrc gitlink against the checkout once.
The index query does not start a filesystem monitor. The export still checks
the worktree for changes. Each new batch reads the selected revision again.
