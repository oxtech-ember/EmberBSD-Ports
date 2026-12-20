# Concurrent cross-bulk builds

`stage-context-supervisor.py` owns the output and stage locks for one
cross-bulk request. The request lists its target and native stages, shared
object roots, and package output roots. The supervisor acquires output roots
in sorted order before stage locks. The worker inherits those lock descriptors
for its complete process session. The SDK keeps lock files open across the
producer lifetime.

The controller writes one tab-separated row per stage with its object root,
work directory and package node. The supervisor and the binary graph read
the same rows. The stage entry registers prefix readers before it starts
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

## Current concurrency boundary

The output-root locks remain exclusive. They protect shared object trees,
package archive directories, and package databases used by the selected build.
The supervisor registers prefix readers only after acquiring these locks. A
second request therefore waits before registering as a reader. The first
request can finish its package database mutations and release its readers
before the next request starts. This avoids prefix-lock error 75 and avoids a
reader/writer deadlock.

The scheduler runs independent packages in parallel inside each request.
Ports workers, application builds and profiles use the same SDK host FIFO.
`CROSS_BULK_CPUS` limits this request within that budget. Nested requests
use the parent make jobserver. A capped request returns idle tokens and
can borrow more as other clients finish.

For maximum parallelism, give one request all the required package roots.
The scheduler can then build a shared library once and start each consumer
when its dependencies are ready. Use separate output roots and independent
package databases for simultaneous requests that must install packages.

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
