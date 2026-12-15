# Change or update a package

Keep package recipes, providers and ABI metadata in Ports. Use the SDK's
existing package controller to plan and build the selected versionless roots.
For ordinary package work, read the [package set guide](package-selection.md)
and the applicable profile documentation.

## Prepare and select inputs

Use one immutable [pkgsrc export stage](pkgsrc-export.md) for all package
metadata queries and builds on the host. Select explicit `PKGPATH` roots for
the requested target and ABI. The controller resolves the dependency closure,
including native tools.

When changing a shared dependency, inspect its direct and transitive consumers.
Keep one recipe and patch set for each dependency. Update provider metadata and
all affected consumers in the same change when the public ABI or package role
changes. See [shared base dependencies](update-ports/base-dependencies.md).

## Plan and build

Use the SDK [package selection commands](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/package-selection.md)
for the normal source edit loop. It plans or builds selected roots through
`scripts/cross-bulk.sh` and reuses compatible work. Do not export a new pkgsrc
copy for an individual recipe query or build.

The optional SDK graph planner records immutable input locks and build
evidence. Use it when the task needs a reproducible graph comparison or
resumable evidence: [export and compare](update-ports/export-graph.md),
[provider comparison](update-ports/compare-providers.md), and
[plan and build](update-ports/plan-and-build.md). It does not replace the
package producers or establish target execution.

When an updated recipe is selected against retained package work, use the
scoped [work-directory refresh commands](update-ports/refresh-workdirs.md).
`patch-refresh` replays the old and current patch series and preserves
compatible sources and objects. `buildlink-refresh`, `package` and
`package-install` update one existing stage under its normal locks. These
operations do not create another pkgsrc export or approve incompatible ABI,
compiler or source changes.

## Revisions and acceptance

Apply the [package revision rules](update-ports/package-revisions.md) only
when installed package output changes for the built role and architecture.
Use the [acceptance checks](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/target-acceptance.md)
appropriate to the package: source checks, host build, package lifecycle,
target execution and application behavior are separate results.

For complete pkgsrc metadata refreshes, use
[work-directory refresh](update-ports/refresh-workdirs.md). The
[daily-wave procedure](update-ports/daily-wave.md) applies only when a task
requests a coordinated upstream update wave.
