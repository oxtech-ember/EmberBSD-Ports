# Package sets

Package sets group versionless package roots for a task. They live in
`profiles/package-sets/*.txt`. Each non-comment line contains one `PKGPATH`.
Add `@native` only when the root must run on the build host. Unmarked roots are
built for the selected target and ABI.

Sets do not contain package versions, dependencies or toolchain choices.
The existing pkgsrc metadata and `scripts/cross-bulk.sh` controller resolve
the native and target dependency closure. An empty selection builds nothing.
The `plasma` set, for example, selects
`sysutils/ember-plasma-session`. Its declared dependencies supply the desktop.

Use the SDK's [package workflow](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/package-selection.md)
to list sets, inspect a set, plan a source build, or build the selected roots.
That guide owns command-line options, SDK configuration and state directory
requirements. The binary-first install and package publication flows belong to
the [SDK client](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/sdk-client.md).

When adding or changing a set, update the versionless roots only. Put recipe
changes in `pkgsrc/` or the owning profile. Keep one shared recipe and let the
dependency graph add providers.

## Shared jobserver and link slots

The SDK passes a shared CPU budget to the Ports controller. Read the
[package scheduling contract](../profiles/common-build-tools/cross/docs/bulk-build.md)
for dependency waves, job tokens and recovery. The SDK owns the
[shared linker resource](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/link-launcher.md).
