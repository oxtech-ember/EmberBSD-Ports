# Shared base dependencies

Use one prepared source and patch set for Ports and OS consumers.

## Shared base dependencies

Keep one canonical Ports recipe for each third-party library shared with the OS
base. The recipe owns the source pin, archive hashes and complete patch set.
Base build rules consume those prepared sources and retain the native OS ABI,
header installation and build integration. SDK tools own host preparation.

Update the canonical recipe and its complete patch set for base libraries,
profiles, boards and applications. Rebuild affected consumers from that shared source.
A builtin provider must prove that its installed source identity matches the
recipe. A matching version string alone does not prove that patches are present.
Keep one installed provider on EmberBSD. Reject a stale base and rebuild it
from the canonical recipe before resuming its consumers. Other systems can retain the
recipe's documented portable fallback. The [libedit contract](../../pkgsrc/devel/editline/README.md)
provides the current source, builtin and regression interfaces.

Some consumers use an ABI shared directly with the OS kernel. For example,
the WPA BSD association-epoch backend must be built against the current
EmberBSD target sysroot's versioned net80211 headers and installed with the
matching kernel and modules. The kernel rejects old or unversioned MLME
requests; a new backend used with an old kernel fails closed when it receives
no accepted association epoch. Update the kernel, modules and userland as a
matched set, and do not build this backend from a stale sysroot. Use the
prepared WPA source so the shared RSN group-key/controlled-port ordering fix
is present as well. The [net80211 association lifecycle contract](https://github.com/oxtech-ember/EmberBSD/blob/main/sys/net80211/association-lifecycle.md)
is the canonical ABI definition.
