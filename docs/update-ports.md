# Plan a Ports update with Codex

The coding agent evaluates a prepared pkgsrc tree, compares immutable locks,
and runs the existing package producers. It inspects failures and patches the
responsible recipe or consumer. These Python standard-library tools do not
select new releases, download sources, run producers, or modify a device.

Use an explicit [EmberBSD SDK](https://github.com/oxtech-ember/EmberBSD-SDK)
source checkout with `PORTS_PLAN_API = 1`. The first compatible SDK revision is
`16afd1d19aaa7a92ab6a51eb92b264a81f93e1fb`. The SDK owns graph validation,
input keys, plans, evidence receipts, hashing, and JSON file writes.


## Shared base dependencies

[Read the shared source and ABI rules](update-ports/base-dependencies.md).

## Export the selected closure

[Export, compare, and validate the selected dependency graph](update-ports/export-graph.md).

## Compare completed provider packages

[Compare source-built provider archives](update-ports/compare-providers.md).

## Compare, build, and record

[Lock plans, run producers, and record evidence](update-ports/plan-and-build.md).

## Package revisions

[Apply package revision rules](update-ports/package-revisions.md).

## Daily upstream wave

[Run the daily profile build](update-ports/daily-wave.md).

## Checks and limits

[Review graph exporter checks and limits](update-ports/daily-wave.md#checks-and-limits).

## Refresh configuration metadata

[Refresh retained work directories](update-ports/refresh-workdirs.md).
