# Plan, build, and record a Ports update

Lock baseline and candidate inputs, then run existing producers and record their results.

## Compare, build, and record

Export and lock the baseline before changing recipes. Then export and lock the
candidate. Use new output names for each immutable snapshot.

```sh
python3 /absolute/EmberBSD-SDK/scripts/ports-plan.py lock baseline-graph.json --output baseline-lock.json
python3 /absolute/EmberBSD-SDK/scripts/ports-plan.py lock candidate-graph.json --output candidate-lock.json
python3 /absolute/EmberBSD-SDK/scripts/ports-plan.py plan baseline-lock.json candidate-lock.json --output plan.json
python3 /absolute/EmberBSD-SDK/scripts/ports-plan.py status plan.json
```

Codex runs the existing producers for ready nodes and checks their real exit
status, logs, packages, and required regressions. The plan's waves express
ordering; they do not allocate build resources or grant installation permission.

The separate `scripts/cross-bulk.sh` helper has a different resume contract.
It reuses an archive by its reuse key (`PACKAGES/reuse-keys`: recipe digest,
provider ABI and target ABI), not by an SDK receipt. Its records cannot
qualify reuse under an update plan. Use the SDK
receipts as success evidence for this workflow. Keep bulk `done` entries scoped
to the separate cross-bulk resume contract.

Use [shared build directories](../../profiles/common-build-tools/cross/docs/shared-builds.md#shared-build-directories)
for successive projects. Select one compatible sysroot and one package
store per ABI. A common MAKECONF is convenient. Equivalent configurations
can use different storage paths. Keep each project's roots and state
separate. Check the per-node reuse decisions in `STATE/reuse` and use
the group's `packaged` receipts to select archives from the shared store.

For a fresh control build, use cross-bulk directly; the graph exporter and SDK
plan/receipt workflow are optional incremental-update tooling.

When running cross-bulk with a prefix-only `PATH`, prepare the common native
command aliases first and invoke the helper with the selected prefix shell. The
aliases provide command names such as `awk` and `sh` without using host tools
outside the selected prefix:

```sh
"$HOST_PREFIX/bin/python3.15" -B -E -S \
  "$PORTS/profiles/common-build-tools/cross/prepare-native-tools.py" \
  --sdk-source "$SDK_SOURCE" aliases --host-prefix "$HOST_PREFIX" \
  --output "$NATIVE_ALIASES"
PATH="$NATIVE_ALIASES:$HOST_PREFIX/bin:$HOST_PREFIX/gnu/bin" \
  BMAKE="$HOST_PREFIX/bin/bmake" MAKECONF="$MAKECONF" PKGSRCDIR="$PKGSRCDIR" \
  "$NATIVE_ALIASES/sh" "$PORTS/scripts/cross-bulk.sh" order "$PKGPATH_LIST" "$STATE"
```

Use the same environment and state for `build`.
Package workers fetch missing sources during the build.
Run `fetch` separately only if you need the sources in advance.
Use `selected-build` for a selection that must also install the final packages.
The controller removes `CODEX_TOOL_CALL_ID` before hashing the environment or
starting recipe queries because this identifier changes for each tool call.

Each completed worker prints `Package time: PKGPATH RESULT Ns`. The elapsed
seconds include package checks, compilation and waits for installation.
Parallel worker times overlap. A target replacement can release waiting
slots to native jobs that do not read the target. A host replacement still
waits for all users of the affected tools.

The `build` phase drains independent runnable packages after a package fails.
Exit 0 means the pass completed without failed or blocked packages; exit 1
means at least one package failed or was blocked. Inspect `STATE/failed`,
`STATE/blocked`, and `STATE/skipped` to resume only affected work. Usage
and validation errors exit 2. To pause a build, send SIGTERM to the PID
in `STATE/build.lock/pid`. The controller finishes its running packages,
releases the state lock and exits 143. Resume with the same order and state.

If another build reads the package database during installation, `build`
continues with independent packages. It retries the deferred packages once
after that work finishes. Exit 75 means the database is still busy. When
the other build releases its prefix, run `build` with the saved order and
state. A single `package-install` also returns 75 for a busy prefix.

```sh
python3 /absolute/EmberBSD-SDK/scripts/ports-plan.py record plan.json target:www/curl \
  --outcome failure --log /absolute/logs/curl.log --output curl-failed.json
python3 /absolute/EmberBSD-SDK/scripts/ports-plan.py status plan.json --receipt curl-failed.json
```

For successful work, use `--outcome success` and at least one `--artifact FILE`.
A failed producer never justifies a success receipt for an older artifact.
A compatibility patch requires a fresh export, lock, and plan. Follow the
[SDK evidence and resume contract](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/ports-plan.md#validate-results-and-resume)
for unchanged dependencies and reusable artifacts.
Reuse follows the common [input key rule](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/input-keys.md). A matching key means reuse
without rereading, rehashing or re-archiving sources, stages or outputs. Use the recorded Git hash or input key to identify those unchanged inputs.
