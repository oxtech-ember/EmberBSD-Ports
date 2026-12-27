# Cross-build common packages

This profile cross-builds selected pkgsrc packages for EmberBSD on macOS.
Clang is the default compiler. AArch64 is the default target; amd64 and
earmv7hf are also supported. Native build tools come from the selected Ports
prefix. Target
headers, libraries and compilers come from the SDK toolchain and sysroot.

Prepare one pkgsrc export for the host. Reuse it for all builds:

```sh
git submodule update --init --depth 1 upstream/pkgsrc
/absolute/native-ports-prefix/bin/python3.15 -B scripts/pkgsrc-export-stage.py prepare /absolute/stages \
    --sdk-source /absolute/EmberBSD-SDK \
    --git /absolute/native-ports-prefix/bin/git --patch /absolute/native-ports-prefix/bin/nbpatch
```

Prepare the target tool directory from the completed application sysroot:

```sh
/absolute/native-ports-prefix/bin/python3.15 -B profiles/common-build-tools/cross/prepare-tools.py \
    --host-prefix /absolute/native-ports-prefix \
    --sysroot /absolute/emberbsd-aarch64-sysroot \
    --sdk-source /absolute/EmberBSD-SDK \
    /absolute/native-ports-prefix /absolute/netbsd-tools /absolute/cross-tools
```

Create a stable cross `MAKECONF` and select the prepared export and toolchain:

```make
EMBERBSD_SDK_SOURCE=/absolute/EmberBSD-SDK
EMBERBSD_HOST_PREFIX=/absolute/native-ports-prefix
.include "/absolute/export/EMBERBSD-HOST-CONFIG.MK"
EMBERBSD_NATIVE_TOOLSET_MAKECONF=/absolute/host-tools.mk
EMBERBSD_CROSS_TOOLS=/absolute/cross-tools
EMBERBSD_CROSS_SYSROOT=/absolute/emberbsd-aarch64-sysroot
EMBERBSD_CROSS_HOST_PREFIX=/absolute/native-ports-prefix
EMBERBSD_CROSS_COMPILER_FAMILY=clang
WRKOBJDIR=/absolute/work
DISTDIR=/absolute/distfiles
PACKAGES=/absolute/packages
.include "/absolute/EmberBSD-Ports/profiles/common-build-tools/cross/mk.conf"
```

Select package roots explicitly. Reuse the state directory for the next edit.
Use the export path printed by the preparation command.

```sh
printf '%s\n' devel/pkgconf > /absolute/package-roots
export BMAKE=/absolute/native-ports-prefix/bin/bmake
export MAKECONF=/absolute/cross.mk.conf
export PKGSRCDIR=/absolute/export/pkgsrc
/absolute/native-ports-prefix/bin/mksh scripts/cross-bulk.sh selected-build /absolute/package-roots /absolute/state
```

`selected-build` installs the selected packages. Use `/absolute/state/order`
as its list to install from a saved schedule without repeating dependency queries.
Use `build` with that same schedule to produce archives. It installs only the
prerequisites needed by other nodes and preserves existing leaf installations.

Use the same state to select exact names, including package revisions.
The command prints one `PKGPATH PKGNAME` row per request, in request order.
Target acceptance runners use `graph-package-name.sh` to resolve and check the
exact installed name from a transferred selection file. For native packages
outside that graph, obtain `PKGNAME` with the selected host `bmake` and add its
`PKGPATH PKGNAME` row to the same file.
Add `@native` to a host node. Missing or duplicate rows stop the command.

```sh
python3 scripts/graph-packages.py /absolute/state devel/pkgconf > /absolute/selection
read -r node name < /absolute/selection
```

Before a recipe update, save its base revision. After the update, check the changed
recipes and the consumers in your graph with
`python3 scripts/check-recipe-consumers.py --base "$base" --state /absolute/state`.
CI checks source lists, release metadata, package commands and literal CMake
`EXACT` requirements. It checks explicit dependency paths in both directions
when the recipe states a literal release, including a change of package base.
Use `--state` for computed versions, options and host dependencies. The graph
provides the resolved package names and direct edges for these checks.
Host and target packages keep their separate identities. API and ABI minimums
can differ from a current release.
Keep hardware acceptance records tied to the exact packages tested.

For a full shell portability audit, set `CHECK_PORTABILITY=yes` in the
selected make configuration before the configure step. To audit an existing
patched work tree, run `bmake CHECK_PORTABILITY=yes _check-portability`
in the exported recipe with the same configuration. The cross profile
skips this source scan by default. It keeps the package and file checks.

Use [package sets](../../../docs/package-selection.md) for SDK-driven builds.
The [pkgsrc export guide](../../../docs/pkgsrc-export.md) explains
stage creation and reuse.

The SDK resolves available logical CPUs. Cross-bulk starts one worker per available CPU and shares job tokens with compatible GNU Make, Ninja and
Cargo builds. `CROSS_BULK_CPUS` sets the CPU capacity. `CROSS_BULK_JOBS` sets
the package worker limit.

Read the [profile and prerequisites](docs/profile.md),
[pkgsrc integration rules](docs/pkgsrc-integration.md),
[package scheduling](docs/bulk-build.md),
[shared outputs and ccache](docs/shared-builds.md),
[reuse keys and binary cache](docs/reuse-key.md), and
[validation commands](docs/acceptance.md). The
[GCC16 compiler guide](../../development-toolchain/cross/README.md) covers
the explicit GCC profile. The Clang profile and GCC16 records have separate
acceptance limits.
