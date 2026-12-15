# Daily upstream wave

Use this procedure for a planned batch update of the active profile.
For an individual change, [plan and build the affected roots](../update-ports.md#plan-and-build).
Keep unrelated packages outside the selection.

1. Sync Ports and the SDK. Prepare or reuse the [shared pkgsrc stage](../pkgsrc-export.md)
   and select the package list for the profile.
2. Reuse compatible state and output directories for the target and ABI.
   [Order and build](plan-and-build.md) the list. Run a separate `fetch` only
   for an explicit prefetch or to prepare an offline build.
3. Check `STATE/reuse` for local and signed archive hits. Inspect `STATE/reuse-misses`
   for changed inputs. Provider interfaces, static libraries and build tools
   determine which consumers need new archives.
4. Report local hits, signed hits, builds and updates. Repair a failed recipe
   and resume the affected work.

Use Ports `build` to create archives. It installs prerequisites that other nodes need.
Use `selected-build` to install all selected packages and their dependencies.

## Checks and limits

For changes to dependency evaluation, follow the [graph checks](export-graph.md#graph-checks).
Check package behavior with the [applicable acceptance steps](../update-ports.md#revisions-and-acceptance).
