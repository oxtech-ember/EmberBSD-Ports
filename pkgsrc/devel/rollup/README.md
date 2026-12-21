# Shared Rollup 5.2.0

This recipe owns the native Rollup parser used by host build tools. It combines
upstream's JavaScript distribution with a parser compiled from the matching
Rust source; it does not install a downloaded `.node` binary or run npm install.
The [5.2.0 release](https://github.com/rollup/rollup/releases/tag/v5.2.0) corresponds
to Git commit `adc6131f4a53208c9e7d9f5054b89b95508675f1`. Both archives and the
Cargo registry inputs are pinned in `distinfo`; crate SHA256 values retain
Cargo.lock's independent integrity checks.

The JavaScript distribution includes its upstream LICENSE.md and its type declarations.
Use the current Node.js provider from Ports. The recipe installs the local N-API
module through the native loader. It adds NetBSD arm64 and x64 mappings.
It does not install optional npm binaries or a separate ESTree type package.

## Build inputs and allocator policy

The recipe includes the [shared Cargo owner](../../../profiles/common-build-tools/cargo.md).
Rust/Cargo and Python are native tools. C/C++/AR commands, flags, package target,
output directory and offline vendor sources are selected explicitly. Native
Darwin and NetBSD/FreeBSD/Linux arm64/x64 metadata defaults are supplied; other
upstream platforms may set `EMBER_CARGO_TARGET` and `ROLLUP_NAPI_BASE` explicitly.
A cross build also needs the matching target Rust std component and target SDK.
These configuration inputs do not establish target execution support.

`libmimalloc-sys2` declares Cargo's `links = "mimalloc_sys2"`. The recipe supplies
a standard target build-script override to link the common
[mimalloc provider](../mimalloc/README.md). Cargo must skip the bundled
native allocator builder. The Rust dependency explicitly enables its `v3`
feature while retaining upstream's existing platform features and global
allocator. No private mimalloc C builder or copy of its portability patches is
maintained here.

Darwin uses the `libmimalloc-embed.3.dylib` supplied by mimalloc 3.7.0nb1
and later. Mold can use the default overriding library from the same package.

ELF addon configurations require `dynamic-tls`; non-Apple AArch64 also requires
`generic-arch`, preserving Rollup's baseline CPU requirement. For that case:

```make
PKG_OPTIONS.mimalloc= -malloc-override dynamic-tls generic-arch
```

On ELF, changing allocator configuration requires rebuilding that shared
provider and incompatible consumers. Configure checks the installed options.
Source fetch and checksum run independently.

Use normal pkgsrc commands with the selected native or cross MAKECONF:

```sh
bmake -C /absolute/pkgsrc/devel/rollup fetch checksum
bmake -C /absolute/pkgsrc/devel/rollup package
bmake -C /absolute/pkgsrc/devel/rollup test
```

Build dependencies must be installed by the ordinary package graph before
configuration. Native generator packages are built with the native profile;
a target compiler does not produce a runnable host parser. Target package
execution and native host execution remain distinct checks.

## Notices

The package installs the crate notices and their Cargo metadata.
The installed `share/licenses/rollup/index.json` lists hashes and license expressions.
For crates without notices, the recipe checks the recorded Git commits and
the upstream license blobs in [origins.json](files/licenses/origins.json).
It preserves metadata and available README files for the remaining crates.

## Source and native checks

```sh
python3 -B -I -S pkgsrc/devel/rollup/tests/source.py
python3 -B -I -S pkgsrc/devel/rollup/tests/source.py \
  --distdir /absolute/distfiles --patch /absolute/declared/patch \
  --license-root /absolute/pkgsrc/licenses --work /absolute/new-source-check
python3 -B -I -S pkgsrc/devel/rollup/tests/pkgsrc-source.py \
  --pkgsrc /absolute/completed-pkgsrc --bmake /absolute/native/bin/bmake \
  --makeconf /absolute/native-mk.conf --native-sdk --shell /absolute/native/bin/mksh \
  --distdir /absolute/distfiles
python3 -B -I -S pkgsrc/devel/rollup/tests/native-loader.py \
  --node /absolute/native/bin/node \
  --source /absolute/patched-rollup/npm/package/dist/native.js \
  --archive /absolute/distfiles/rollup-5.2.0.tgz
```

The source test checks both archives, the Cargo registry checksums, the native
loader patch and the allocator selection. Run the native addon smoke test
with the matching Node.js package. Run target executables only on the target.
