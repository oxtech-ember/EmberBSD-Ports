# Cargo with separate host and package tools

The optional `lang/rust/emberbsd-cargo.mk` include is exported from
[cargo.mk](cargo.mk) with the stdlib-only [configuration helper](cargo-config.py).
A recipe includes it instead of `lang/rust/cargo.mk`. The upstream include still
owns crate downloads, checksums, vendoring, ordinary Cargo targets and job count.
No compiler or package is installed by the helper.

The include declares the shared `rust-bin` and Python 3.15 as native
`TOOL_DEPENDS`. It uses pkgsrc's `RUST_TYPE=native` routing so a cross package does
not acquire a target Rust compiler through buildlink. The actual `rustc` and
`cargo` paths are explicit members of `EMBER_CARGO_PREFIX/bin`. This routing is
not permission to use an unrelated compiler from the host PATH.

For native packages the prefix defaults to `TOOLBASE`, and CC, CXX, AR,
CPPFLAGS, CFLAGS, CXXFLAGS and LDFLAGS come from the selected pkgsrc configuration.
For cross packages the prefix defaults to `EMBERBSD_CROSS_HOST_PREFIX`; native
commands and flags come from `NATIVE_*`, while CC/CXX/AR and ordinary package
flags retain the target configuration. The platform profile selects Clang or an
explicit GCC alternative. The adapter does not change compiler family or retry
with another compiler.

Cross recipes must supply `EMBER_CARGO_TARGET` as the upstream Rust triple and
declare their matching target std component as a host tool/data dependency.
On a Darwin cross host, the shared Cargo rules set `SDKROOT` from
`OSX_SDK_PATH` for build scripts and procedural macros. This keeps the
host linker usable after a macOS SDK update. The target compiler and
linker keep their explicit target sysroot.

Native recipes may leave the target empty; configure reads it from the selected
`rustc -vV`. A supplied native target must match that host. Cross host and target
must differ. The caller still owns agreement between the Rust target, C/C++
driver, sysroot and runtime. This adapter does not qualify an arbitrary target
profile or install its standard library.

`EMBER_CARGO_HOST_CC`, `EMBER_CARGO_HOST_CXX`, `EMBER_CARGO_HOST_AR` and the four
`EMBER_CARGO_HOST_*FLAGS` variables allow a recipe to pass explicit native inputs.
`EMBER_CARGO_HOST_LINKER_LAUNCHER` and `EMBER_CARGO_TARGET_LINKER_LAUNCHER`
accept explicit command prefixes with shell quoting. They apply only to Rust
linker wrappers, before that side's CC and LDFLAGS; C/C++ compilation and archive
commands remain independent. Empty values preserve the original direct driver.
Native mode uses the host launcher for its package and rejects a separate target
launcher. Cross mode keeps both selections independent. For the SDK link
launcher, supply the selected Python and `scripts/link-launcher.py` command
with a trailing `--`. The helper does not discover a launcher or hold a slot
around an entire Cargo build.

`EMBER_CARGO_CONFIG` and `EMBER_CARGO_OUTPUT` default inside WRKDIR. Configuration
runs after ordinary build dependencies and wrappers have been prepared. Fetch
and checksum do not execute Rust, Python configuration or a C/C++ compiler.
Normal pkgsrc policy and source/license checks still apply.

The generated configuration uses an explicit package target even for native
builds. This preserves Cargo's separation between target Rust flags and native
build scripts/proc macros. Linker wrappers retain their command arguments and
only their side's LDFLAGS. Cargo's forced environment selects both exact and
underscore target spellings recognized by the `cc` crate, along with HOST/TARGET
and generic host variables. Since the `cc` crate ignores CPPFLAGS, those
arguments live in the C/C++ wrappers, before caller CFLAGS/CXXFLAGS. CPPFLAGS
environment entries are cleared to avoid applying options such as `-include`
twice in other build scripts. C/C++ flags retain shell quoting. The caller supplies
pkgsrc's explicit tool PATH; only the selected command is resolved, with no
fallback if it is missing. Wrapper symlinks retain their dispatch spelling.

The runner uses the generated configuration, an isolated CARGO_HOME and offline
mode. It removes the inherited RUSTFLAGS/CARGO_ENCODED_RUSTFLAGS variables after
the recipe's explicit RUSTFLAGS were captured in target configuration, because
those environment variables override Cargo's target flag tables. Undeclared
Rust compiler wrappers are rejected. `cargo install` receives an explicit target
because upstream ignores `build.target` for that command. Exit status and the
normal pkgsrc process group are preserved.

## Shared crate compatibility patches

A recipe with a lockfile migrated to the shared dependency graph sets
`EMBER_CARGO_PATCH_SET=yes`. After pkgsrc prepares its checksum-verified vendor
source and before Cargo configuration, the common [registry](cargo-patches/registry.json)
applies version-specific patches with the selected GNU patch at
`EMBER_CARGO_PATCH_TOOL` (default `${EMBER_CARGO_PREFIX}/bin/gpatch`). The
resolved tool must be inside the selected host prefix. The registry checks each
controlled input and output file hash, rejects unknown bytes and symlinks, uses
zero fuzz, and preserves the archive checksum while updating any affected
Cargo file checksums. Repeating configuration accepts the already-patched files.

These source adaptations are maintained by EmberBSD with AI assistance; the
original crate licenses remain applicable.

A recipe which keeps upstream `lang/rust/cargo.mk` (for example, a Meson
consumer) sets `EMBER_CARGO_PREFIX` to the selected host prefix and
`EMBER_CARGO_PATCH_SET=yes` before including the exported
`lang/rust/emberbsd-cargo-patches.mk` after `lang/rust/cargo.mk`. The bmake
conditional is evaluated when the include is read. This reuses the helper without changing its Cargo runner or
host/target tool configuration. The adapter orders that hook before its own
configuration.

A recipe can set `EMBER_CARGO_PATCH_CRATES` to an explicit list of crate names with versions
when its upstream lockfile needs only selected patches. Each named crate must occur in both
the registry and the prepared vendor tree. An empty list keeps the full patch set.

The build graph and archive lookup use the same selection. They include the
patch helper, each selected registry entry and the patch bytes. For an implicit
selection, they use the registry entries in `CARGO_CRATE_DEPENDS`. When the
vendor list is unavailable, they include the full registry. Changes to other
entries do not invalidate a package with a known selection.

The recipe still owns its Cargo.lock, exact crate list and checksums. Update
those together with any direct dependency constraints; the patch set does not
by itself upgrade a lockfile or establish macro compatibility. Run
`tests/cargo-patches.py --prefix /absolute/host-prefix --patch /absolute/host-prefix/bin/gpatch`
and the affected package's actual consumer tests when extending the registry.
File creation and removal use `/dev/null` patch headers and a null `before` or
`after` hash respectively. The helper validates absent paths, symlinks and the
complete staged result before writing. A failed write can leave a partial state;
the next invocation rejects it rather than assuming it is valid.

The `malloc_buf` 1.0 patch uses an aligned pointer for a null, empty array and
tracks whether its storage is owned before dropping and freeing it. Its Rust
layout changes; rebuild consumers when selecting this patched crate.

`tests/cargo-patch-hook.py` checks the common bmake pre-configure hook with a
real selected-prefix patch tool and a checksum-preserved crate fixture.
`tests/cargo-consumers.py` runs offline consumers of the shared patches against a prepared
patched vendor tree using the selected host Cargo, linker and SDK job resolver;
`--help` lists the selected SDK source, jobs override, vendor paths and cases.
Use `--case wgpu-sync-std --case wgpu-sync-local --case dashmap-locks --case tensor-reads` with a patched desktop
vendor directory to test nested reads, contention, deferred unlock and write-to-read downgrade.
Use `--case postcard-frames` to test consecutive COBS frames, optional delimiters and invalid input.
The caller holds the normal prefix and link locks.
`tests/cargo-miette-compat-darwin.py` compiles and runs a small offline miette
derive and Unicode-width consumer with the selected Darwin host tools; its
`--help` lists the prepared vendor and Cargo cache inputs.

## Desktop application lockfiles

Select one application by its Ports path. For example, select `math/gridcraft`
for the spreadsheet editor. The other editors are independent package roots.
The [desktop include](cargo-desktop.mk) resolves registry packages once at
configure time. It keeps Git revisions from the release lockfile. The resolver
can read only the archives in the package's verified vendor directory.
The build then uses Cargo's frozen mode.

Use `DESKTOP_GIT_PATCHES` for changes to a shared Git dependency.
Each pair gives a workspace pattern and the patch name without `.patch`.
For example, `egui-* egui-wgpu31` selects the same patch for all matching
egui workspaces in this recipe. Export the file from
[`desktop-patches`](desktop-patches) into `lang/rust/emberbsd-desktop-patches`.
The include registers each file in `EMBERBSD_RECIPE_INPUTS`. Both reuse keys
then track changes to the selected files.

For a source update, change the dependency constraints in the application and
its providers together. Keep shared crate patches in the registry. Use the
same manifest changes to resolve a new lockfile with the SDK Cargo tool.
Use the same Cargo configuration, packages and features as the release build.
For AArch64, add `--target aarch64-unknown-netbsd -e normal,build --frozen` to `cargo tree`.
Compare each selected registry version with the latest stable, non-yanked release.
Use `cargo tree -i NAME@VERSION` with the same selection to find the consumer that pins an old API.
Check Git forks and path overrides separately. A lockfile also lists unused platforms and test packages.

PdfCraft uses the registry version of lopdf with its object and reference limits.
Its [adapter](cargo-patches/lopdf-0.48.0-pdfcraft.patch) carries the changes from
[PdfCraft 0.23.2](https://github.com/storytold/pdfcraft/tree/v0.23.2/vendor/lopdf).
The original crate license applies. Open CAD Studio uses the upstream library without that adapter.

Use one D-Bus type system for the target. AccessKit, AT-SPI, the desktop
portals and the keyring store use zbus 6. Its default runtime drives each
connection.
Check the selected target with `cargo tree --frozen --offline --target TRIPLE -e normal,build`.
A dependency on another target can still select zbus 5 in the workspace lockfile.

Keep the release Git revisions pinned. Supply the resolved files under
`LOCKS/NAME/Cargo.lock`, with the same case as the source archive.

Run [artcraft-inputs.py](../../scripts/artcraft-inputs.py) with the SDK Python.
Set `EMBERBSD_SDK_SOURCE` to the absolute path of the SDK source tree.
The generator reads each archive in blocks and calculates its digests in one pass.
The SDK selects the number of parallel readers. Set `CROSS_JOBS` to override it.
Use `--distdir DISTDIR --locks LOCKS --output PKGDIR DISTNAME ...`.
For one package, use its recipe directory and one source name, for example
`OpenCADStudio-2026.51`. For the ICU4X generator, pass `--suffix .crate`.
For the shared ArtCraft table, use
`pkgsrc/editors/wordcraft` and all nine ArtCraft source names. The table
groups identical inputs. Each recipe selects only its own groups.
One release can use several revisions of a Git workspace. The generator
selects each shared patch from the crate and revision in the application
lockfile. Add the source change once under `desktop-patches/` and register
the crate in `CRAFT_PATCHES`.
Keep application patches in the recipe's `patches` directory. Start each
patch name with `patch-APP_` to keep names unique. Link that recipe's
`distinfo` to `../../editors/wordcraft/artcraft.distinfo` before regeneration.
If only application patches changed, run the generator with
`--patches-only --output pkgsrc/graphics/vectorcraft` for that recipe.
This keeps the other recipes and archive checksums intact. Regenerate the
full catalog for changes to source versions, manifests or lockfiles.
The generator checks the registry checksums and Git revisions.
Verify that an offline build reproduces the selected lockfile before release.

## Shared native library inputs

A recipe may pass `--build-script-overrides /absolute/links.toml` through
`EMBER_CARGO_CONFIGURE_ARGS`. This is Cargo's official
[build-script override](https://doc.rust-lang.org/cargo/reference/build-scripts.html#overriding-build-scripts),
not a replacement crate builder. The input contains tables keyed by the crate's
`links` value, for example:

```toml
[mimalloc_sys2]
rustc-link-lib = ["dylib=mimalloc"]
rustc-link-search = ["/absolute/selected-buildlink/lib"]
```

The helper places those entries under `target.<package-triple>.<links>`. Cargo
then skips that dependency's native build script. The recipe must declare the
shared library dependency and preserve its options, ABI, flags, notices and any
metadata normally produced by the skipped script. This does not itself prove
that a particular crate is compatible with the chosen shared library.

## Verification

```sh
python3 -B -I -S profiles/common-build-tools/tests/cargo-config.py
python3 -B -I -S profiles/common-build-tools/tests/cargo-pkgsrc.py \
  --pkgsrc /absolute/completed-pkgsrc --bmake /absolute/native/bin/bmake \
  --makeconf /absolute/native-mk.conf --shell /absolute/native/bin/mksh
python3 -B -I -S profiles/common-build-tools/tests/cargo-cppflags.py \
  --cc '/absolute/selected/clang -isysroot /absolute/SDK -mmacosx-version-min=26.0' \
  --cxx '/absolute/selected/clang++ -isysroot /absolute/SDK -mmacosx-version-min=26.0' \
  --ar /absolute/selected/llvm-ar --shell /absolute/selected/mksh \
  --tool-path /absolute/selected:/usr/bin:/bin
```

The first suite runs CLI and tool-wrapper fixtures for native/cross separation,
quoted arguments, explicit GCC selection, missing-input refusals, build-script
override tables and Cargo status/environment handling. The second executes the
include in a real pkgsrc view: fetch/checksum, native TOOL_DEPENDS, both configure
routes, refusal of the wrong Rust dependency role, and the selected NetBSD
LLVM libunwind runtime dependency for cross-target packages. Darwin native Cargo
tools do not receive that target runtime edge. The cross case uses a minimal
metadata fixture and does not qualify the full cross profile. Neither test
compiles crates: Rust identity and tool execution are
explicit fixtures. The third test executes the selected C/C++ preprocessors for
both tool roles using a header directory with spaces and defines supplied only
through CPPFLAGS, with a later CFLAGS/CXXFLAGS override. Removing CPPFLAGS or its
required define must fail. It passed with the explicitly declared initial Apple
Clang, SDK and deployment inputs; only preprocessing runs, with a fixture Rust
identity. It does not execute the Rust `cc` crate or qualify a target binary.

With an installed native Rust/Clang prefix and a checksum-verified pkgsrc vendor
directory containing `cc` 1.4.6 and its dependency closure, run the actual crate
regression:

```sh
"$HOST_PREFIX/bin/python3.15" -B -I -S \
  profiles/common-build-tools/tests/cargo-cc.py \
  --host-prefix "$HOST_PREFIX" --vendor "$PREPARED_VENDOR" \
  --work "$NEW_WORK_DIRECTORY" --sdk-root "$MACOS_SDK" \
  --utility-path "$SELECTED_TOOL_PATH" --deployment-target 26.0
```

This offline, single-job check compiles the real `cc` build script, C and C++
archives, then links and runs a native Rust executable. Both languages need an
include path and define supplied only by CPPFLAGS; CFLAGS/CXXFLAGS supply the
later value of a shared define. Removing the include path or required define must
fail. Inherited compiler/archive variables are deliberately invalid, so success
also exercises Cargo's forced tool selection. The current checked route is
native Darwin with Rust 1.99.1 and Clang 23. Cross Rust execution, Cargo's skipping
of a real shared-library build script, and Rollup/mimalloc ABI and loader behavior
still require their own consumer checks.

The launcher process regression uses the real SDK link launcher and observed
link-driver fixtures. Host and target links must hold a host link slot for
their short fixture command; C compilation does not. Linker status is retained.
Removing only the launchers must leave the fixture linking without a slot.
No compiler runs.

```sh
python3.15 -B -I -S profiles/common-build-tools/tests/cargo-linker-launcher.py \
  --sdk-source /absolute/EmberBSD-SDK --shell /absolute/native/bin/mksh \
  --work /absolute/NEW_CARGO_LINK_TEST
```

The actual `cargo-cc.py` test also accepts `--linker-launcher` with the same
explicit command prefix, so its real Rust build scripts and final native link
can use the host link slots while the C/C++ build-script work stays separate.

The Windows link transition is checked against actual prepared registry
sources with `tests/windows-link-calls.py --vendor /absolute/vendor` (repeat
`--vendor` when the affected crates come from multiple prepared trees). It
checks the current macro call grammar and same-file type-name collisions;
Windows target execution remains a separate check.
