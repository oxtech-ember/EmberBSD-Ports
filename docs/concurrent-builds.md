# Concurrent cross-bulk builds

`stage-context-supervisor.py` owns the output and stage locks for one
cross-bulk request. The request lists its target and native stages, shared
object roots, and package output roots. The supervisor acquires output roots
in sorted order before stage locks. The supervisor keeps each active
producer locked until the owned process session drains.

The controller writes one tab-separated row per stage with its object root,
work directory, package node and absolute archive path. A dash marks an unknown archive.
The supervisor and binary graph read the same rows. Workers check the work
directory and the planned archive before they start a producer. The stage entry registers prefix readers before it starts
the selected shell. The reader descriptors stay open across `exec`.

When another request owns a required root or stage, the supervisor retries
only the SDK `ContextLocks` busy error. It does not treat malformed lock state
or other SDK errors as contention. The retry checks pending signals between
attempts. A signal while waiting returns the normal `128 + signal` status and
releases every lock already acquired. It does not start the build command.

After a waiting request acquires the locks, its ordinary cross-bulk worker
rechecks package state, source inputs, installed package identity, and archive
receipts while it holds the stage locks. This lets the worker reuse completed
work from the previous request. The lock alone never establishes that an
artifact is current.

## Share output directories

Give each request a separate `STATE`. Use the same `WRKOBJDIR` and `PACKAGES`
for compatible builds. The supervisor first locks these roots and registers prefix readers.
This lets a request finish its installs before another request enters.

For `build`, the scheduler can share the roots when all remaining tasks only create target archives.
At a worker boundary it sends the remaining package names to the supervisor.
The supervisor pins the package databases for reading, keeps the work and archive locks
for those tasks and releases the other locks. A second request can now verify a shared library
and build an independent consumer. A writer waits for the read phase to end.
The supervisor keeps the locks if a writer already owns a database and retries while the build runs.

`selected-build` installs its leaves and keeps exclusive access.
Paired stages, binary graph projections and plans with unknown archive locations also keep exclusive access.
A request for the same work directory or archive waits until its producer stops.
A signal stops the owned session before the supervisor releases its locks.

The scheduler runs independent packages in parallel inside each request.
Ports workers, application builds and profiles use the same SDK host FIFO.
`CROSS_BULK_CPUS` limits this request within that budget. Nested requests
use the parent make jobserver. A capped request returns idle tokens and
can borrow more as other clients finish.

For maximum parallelism, give one request all the required package roots.
The scheduler can then build a shared library once and start each consumer
when its dependencies are ready. Separate output roots and independent
package databases also permit simultaneous installs.

## Measure scheduler tail latency

Run the synthetic Ninja benchmark only when evaluating scheduler changes. It
reports total time, compiler overlap and RSS, the compile tail after short
packages finish, and their package drain time.

```sh
/absolute/host-prefix/bin/python3.15 -B scripts/tests/cross-bulk-ninja-tail.py \
    --sdk-source /absolute/EmberBSD-SDK \
    --host-prefix /absolute/host-prefix
```

The default scenario uses five synthetic package workers. `--waiting-replace`
measures how a package replacement waits for active readers before its
dependents start. Increase `--units` when the long-running worker finishes
before the scheduler can grant parallel jobs. The fixture exercises the
production scheduler and package tools. Verify real packages separately. The tool removes its private `/tmp` work directory
when it exits.
