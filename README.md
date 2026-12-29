# EmberBSD Ports

EmberBSD Ports owns pkgsrc recipes, portability patches, shared dependency
profiles and source probes for [EmberBSD](https://github.com/oxtech-ember/EmberBSD).
It uses pkgsrc for source retrieval, dependency resolution and package creation.
It does not store source archives or built packages.

Read the [EmberBSD Developer Guide](https://github.com/oxtech-ember/EmberBSD-Docs/blob/main/modules/ports.md)
for the Ports role and dependency model. SDK owns host setup, package selection
and orchestration. Ports owns package metadata, recipes and build behavior.

## Development path

1. Install or select a compatible native SDK by following the
   [SDK installation guide](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/bootstrap-client.md).
2. Select versionless package roots and build them through the SDK's
   [package workflow](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/package-selection.md).
   The SDK uses the existing locked controller in `scripts/cross-bulk.sh`.
3. Read the [pkgsrc export contract](docs/pkgsrc-export.md) when preparing or
   changing the shared recipe tree.
4. Read [package update rules](docs/update-ports.md) when changing package
   versions, dependencies or providers.
5. Follow the applicable profile guide for
   [common cross-builds](profiles/common-build-tools/cross/README.md),
   [native development tools](profiles/development-toolchain/README.md), or
   [graphics and application dependencies](profiles/common-graphics/README.md).
6. Keep probes and their limits with the relevant
   [probe](probes/) or [package profile](profiles/) documentation.
7. Build and publish host tools for NetBSD amd64 as native packages by
   following the [NetBSD host repository guide](docs/netbsd-host-repository.md).

Select explicit `PKGPATH` roots for the requested target and ABI. The package
graph adds native tools and target dependencies. A package set is a list of
roots, not a second recipe catalog or dependency resolver. An empty selection
does no work.

For a home automation controller, select the optional
[smart-home set](probes/smart-home/README.md). It keeps the controllers,
broker and radio bridges out of the default SDK.

For music, DLNA and network storage, select [media-server or nas](probes/home-server/README.md).
The two optional sets share the WebDAV provider.

[Device profiles](probes/device-profiles/README.md) cover wired gateways,
MQTT wall panels, offline voice commands, Plasma Mobile and Plasma Bigscreen.
Select the WebAssembly interpreter separately with `--package lang/wamr`.

## Host prerequisites

The SDK selects native tools from the chosen host prefix. Clang cross builds
require [ccache](profiles/common-build-tools/cross/docs/shared-builds.md#ccache) in that prefix.
Check the [compiler selection](https://github.com/oxtech-ember/EmberBSD-SDK/blob/main/docs/sdk-client-application.md)
before using the binary channel. If the `sdk-c` set is empty, select a prepared
development SDK or configure a Ports provider with the required tools.

## Package integration

The [pkgsrc export guide](docs/pkgsrc-export.md) defines the pinned upstream
tree, local recipes, shared export stages, and checks. Keep package recipe and
dependency details with their canonical profile or update guide.

## Package revisions

Use the [package revision rules](docs/update-ports/package-revisions.md).

## Probes and toolkit recipes

Experimental work remains under `probes/` until package integration and the
intended runtime are checked. Canonical recipes remain under `pkgsrc/` and
shared profiles remain under `profiles/`. Their documentation records source
provenance and the boundary of each check.

## Contributions and provenance

Write repository documentation in English. Record upstream versions, source
URLs, archive hashes, licenses and patch origins with each recipe. Preserve
upstream copyright and SPDX notices. Mark patches as local, submitted upstream
or accepted upstream. Keep logs and downloaded artifacts outside Git.

Examples belong in
[EmberBSD Examples](https://github.com/oxtech-ember/EmberBSD-Examples).

## Related EmberBSD projects

- [EmberBSD](https://github.com/oxtech-ember/EmberBSD) owns the OS, drivers and system builds.
- [EmberBSD Docs](https://github.com/oxtech-ember/EmberBSD-Docs) explains public concepts and module boundaries.
- [EmberBSD Examples](https://github.com/oxtech-ember/EmberBSD-Examples) owns standalone demonstrations.
- [EmberBSD SDK](https://github.com/oxtech-ember/EmberBSD-SDK) owns native host setup, package orchestration and release tools.
- [Ember Agent Skills](https://github.com/oxtech-ember/Ember-Agent-Skills) provides development and Ports workflows for coding assistants.

## Connect developer skills

Install [Ember Agent Skills](https://github.com/oxtech-ember/Ember-Agent-Skills#use-in-your-development-environment)
with the method supported by your coding environment. For Codex CLI, run these commands.

```sh
codex plugin marketplace add oxtech-ember/Ember-Agent-Skills --ref main
codex plugin add emberbsd-development@ember-agent-skills
```

Start a new conversation and ask `$emberbsd-port-software` to change or repair
a shared package. Follow the [installation and update guide](https://github.com/oxtech-ember/Ember-Agent-Skills#use-in-your-development-environment)
for other assistant environments.
