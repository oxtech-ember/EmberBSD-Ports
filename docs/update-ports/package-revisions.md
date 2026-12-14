# Package revisions

Change a package revision only when installed files change for its built role and architecture.

## Package revisions

A new revision changes the package name and the reuse key. The first
producer builds the new revision. Other hosts can use a matching signed
archive after publication. A successful build retires its work directory.
The compiler cache can still supply unchanged objects. Change the revision
only when installed files change for the built role and architecture. Follow the
[package revision rules](../../README.md#package-revisions). Do not change the
revisions of consumers when a provider keeps its SONAME. Do not change a
revision for test, documentation or alignment changes. Before you push a
revision change, run `python3 scripts/check-cross-revisions.py pkgsrc --base
origin/main`; it rejects a bookkeeping bump. See the
[cross-bulk reuse key](../../profiles/common-build-tools/cross/docs/reuse-key.md#reuse-key).
A local change that you only try does not need a revision change, a signed
release or an upload: use the narrowest scoped recovery (`patch-refresh`,
`buildlink-refresh`, reconfigure or `package-install`) on the work directory of
a failed build.
