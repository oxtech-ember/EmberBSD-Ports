# GCC16 installed package checks

## Installed FFTW, Readline and ncurses

On 2026-10-18 the ordinary `math/fftw`, `devel/ncurses` and `devel/readline`
recipes cross-built `fftw-3.3.11`, `ncurses-6.6` and `readline-8.3nb1`
with GCC 16.2.0 for the pinned E34 AArch64 sysroot. The packages retain
normal pkgsrc ownership and dependencies on the runtime-only GCC16 package.
Use the explicit GCC16 configuration from the
[GCC cross compiler guide](../../../development-toolchain/cross/README.md)
and each recipe's normal `package` target;
install the resulting archives with target `pkg_add`, with ncurses before
Readline. Host tool installation and target installation are separate.
For an archive rebuilt under the same package version, use `pkg_add -U`.
An ordinary `pkg_add -u` can return success without replacing that version.

The installed [FFTW contract](../../../../probes/fftw/README.md#numerical-contract)
passes for double/float and pthread/OpenMP: four consumers, each checking
analytical spectra, inverse recovery, real transforms and two workers.
The upstream double and float `bench` verification sets also pass.
Deleting FFTW makes two consumers fail with the expected missing-library
diagnostic. Reinstallation restores all four and passes package integrity.

The unchanged Readline 8.3 `examples/rltest.c` runs against installed
`libreadline.so.8` and `libncurses.so.6`. Pipe input and an actual SSH PTY
pass input/history checks. In the PTY, backspace changes `betx` to `beta`,
Ctrl-P recalls it, and the upstream history listing reports both entries.
Deleting Readline produces the expected loader refusal; reinstalling ncurses
and Readline restores the consumer. All three packages pass `pkg_admin check`.
All 3976 package payload entries match the archives, SDK and installed VM:
regular-file SHA256 hashes, symbolic-link targets and permission modes.
The six FFTW DSOs, Readline/history, five ncurses DSOs and GCC16
`libgomp.so.1`/`libgcc_s.so.1` also pass a separate 15-library hash comparison.

The fresh ordinary ncurses archive contains 1861 regular terminfo entries
and 1038 relative aliases. All 2899 entries match the SDK and installed VM.
The earlier archive omitted those aliases and failed `nxterm` lookup.
The replacement passes `infocmp nxterm`; `tput -Tnxterm colors` returns eight.
Readline PTY editing and history also pass with this replacement.
The full packing-list and installed-package checks retain their distinct scope.

The FFTW, ncurses and Readline `.la` files still contain absolute SDK search paths.
Repairing that cross-build metadata and producing portable replacement
archives remain pending; the ELF runtime checks above do not verify `.la`
portability. Full ncurses terminal coverage, upstream library suites,
physical-board performance and KiCad integration remain separate.

### Archive identities on cross hosts

The common cross profile requires native pkg_install 20260227nb8 or newer.
It writes numeric root IDs through `pkg_create -u '#0' -g '#0'`.
The archive omits user and group names for numeric selections. This avoids
host NSS lookup of target accounts such as wheel. Logical install ownership
remains `REAL_ROOT_USER=root` and `REAL_ROOT_GROUP=wheel`.
`PKG_CREATE_OWNER` and `PKG_CREATE_GROUP` control archive defaults independently.
Named ownership and explicit named PLIST entries retain their existing lookup.

Run the archive regression with the newly built native pkg_create:

```sh
python3 profiles/common-build-tools/tests/pkg-create-numeric-owner.py \
    --pkg-create /absolute/native/pkg_create --work /absolute/new-owner-check
```

The optional `--valgrind /absolute/valgrind` checks the same real operations
under Memcheck. Invalid numeric selections must return status 2.

### Installed Bash loadable metadata

Cross NetBSD Bash 5.3.20nb1 installs a target-native `Makefile.inc`.
Its install commands use target `/usr/bin/install` and ordinary file modes.
It contains no host owner/group arguments or producer build directory.
The loadable compiler follows the caller's CC, with the native cc default.
Build-time commands and ordinary native packaging remain unchanged.

```sh
python3 profiles/common-build-tools/tests/bash-loadable-metadata.py \
    --stage /absolute/bash-stage/usr/pkg \
    --source /absolute/bash-source/examples/loadables \
    --make /absolute/native/gmake --cc /absolute/cross/clang \
    --readelf /absolute/native/llvm-readelf --work /absolute/new-loadable-check \
    --forbid /absolute/native-prefix --forbid /absolute/producer-objects
```

The check uses the actual installed sample and unmodified upstream hello source.
It builds an AArch64 shared object. It does not execute the target module.
