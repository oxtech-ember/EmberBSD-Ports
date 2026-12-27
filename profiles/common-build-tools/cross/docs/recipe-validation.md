# Recipe and package validation

`tests/cross-tools.py` explicitly selects the GCC profile and checks GCC tool
composition, refusal of existing output,
missing host tools, target Info utility routing and the pkgsrc runtime
dependency. It does not execute target binaries on the host.
`tests/cross-runtime-perl.py` checks staged target Perl dependency and shebang
selection, refusal when Perl is absent and the platform has no stored Perl
config.sh, and unchanged native behavior.
`tests/cross-perl-run-unstaged.py` checks that six real `perl:run` recipes are
accepted before the target Perl is staged when the platform has a stored Perl
config.sh, with a target `PERL5` and a host build Perl, and refused without it.
`tests/cross-runtime-bash.py` uses the real OCCT recipe. It reproduces the
unpatched refusal, checks target runtime and host generator dependencies,
executes a host generator, and runs the real interpreter replacement target.
It also checks unchanged native selection and the run dependency when the
target Bash is not staged, also with a host platform Bash. The real
`textproc/cwdiff` recipe uses `REPLACE_BASH` without `bash:run`; it must get
the target interpreter and the target Bash run dependency. These checks do not run target Bash;
installed target execution and package lifecycle acceptance remain separate.
`tests/cross-recipe-targets.py` queries the real chrony and Aravis recipes
with bmake. A cross chrony configure must name the target system, release
and machine. Cross Aravis must give Meson the build host `glib-mkenums` and
`glib-compile-resources`. Native builds must keep both recipes unchanged.
On a macOS host the native queries select Darwin, so they do not cover a
native NetBSD build.
`python3 -B tests/prepare-tools-target.py --sdk-source SDK NEW_WORK` runs the real
helper with fake amd64 tools. It needs no compiler or pkgsrc export. It checks the
imports, every composed link, a wrong compiler and existing output.
`tests/prepare-tools-clang.py` exercises the default Clang route with the selected
host-prefix Python and Clang. It reuses the SDK producer fixture to make a
synthetic completed sysroot, then compiles assembly and links relocatable ELF
objects for AArch64 and amd64 through the prepared assembler and linker routes.
That fixture validates command composition only; it is not target-runtime or
ABI acceptance. The test also checks missing/mismatched sysroot refusals and
queries real pkgsrc package metadata with bmake. Supply the `pkgsrc` tree of a stage made by
`scripts/pkgsrc-export-stage.py prepare` so the `cross.NetBSD.mk` overlay is applied, together
with the selected host prefix. The test creates a private synthetic OS TOOLDIR
inside `NEW_WORK` and does not write into an installed OS TOOLDIR:

```
python3.15 -B profiles/common-build-tools/tests/prepare-tools-clang.py \
  --sdk-source SDK --host-prefix HOST_PREFIX \
  --pkgsrc PKGSRC_EXPORT --bmake HOST_PREFIX/bin/bmake NEW_WORK
```

The existing fake GCC composition and cross-profile tests pass
`--compiler-family gcc` explicitly. Cross profile metadata selects GCC only
with `EMBERBSD_CROSS_COMPILER_FAMILY=gcc`; Clang is the default.
In this helper, the GCC16 `host.py` resolves `sdk_source` to the LLVM module.
That module therefore defines the same `PRODUCER_QUARANTINE`; the test compares both values.
`python3 -B tests/cross-targets.py --sdk-source SDK BMAKE NATIVE_INPUTS_MK`
checks both target tool compositions,
real make variable expansion, runtime-provider selection and mixed-target rejection.
`NATIVE_INPUTS_MK` must set the host prefix and make mapping documented in
[native-toolset.md](../native-toolset.md). It must not replace the synthetic target
compiler or sysroot inputs. The test retains the target/TLS checks and rejects
native role aliases, reserved variables and ABI flag overrides.
Run this real make check with an installed native Ports prefix.
`tests/cross-libc.rb BMAKE NEW_WORK` exercises the actual pre-extract guard:
canonical aliases pass; four missing and four divergent libc paths fail.
That guard detects inconsistent copies, not the origin of an otherwise
consistent sysroot. See [the separate provenance requirement](../sysroot.md).
`tests/host-msgfmt.sh` checks the opt-in on native/cross pkgsrc configurations,
preserved defaults and libintl, rejection of invalid tools and a real
translated plural/context catalog consumer on the Mac host.
`tests/host-cmake.sh` checks the native/cross selection, preserved defaults,
version and companion-tool guards, and a compiled/installed host C/C++ consumer.
The [Go discovery repair](../gettext-go-detection.md) rejects unrelated programs
named `go` and preserves compiler preference and explicit overrides.
`tests/host-gettext-xml.sh` checks installed XML translation after the direct
libxml2 link repair in gettext-tools 1.0nb1. Maintained and generated makefiles
carry the same change; the macOS host package retains its XML functionality.
`tests/ninja-cross.sh` checks native/target command separation and pkgsrc's
parallel-build limit, including an unset job count and `MAKE_JOBS_SAFE=no`.
Ninja declares `od` for its upstream `src/inline.sh` data generator. The tool
comes through pkgsrc's selected provider; no system path is embedded in the
recipe. `tests/ninja-inline.py` queries the real exported recipe and runs the
unchanged script with selected `od`, `sed` and `printf`, checking exact bytes and the
missing-`od` failure. Native package installation is a separate check.
The native Python bootstrap forwards the selected job count through
`--bootstrap-jobs` to its final self-rebuild, including pkgsrc serialization.
Omitting that upstream extension retains Ninja's original default. The
`tests/ninja-bootstrap-jobs.py` check executes the actual option parser and
final child invocation with a recording subprocess, and queries the real
native recipe's normal and serialized commands; it runs no compiler.
`tests/cross-generators.sh` checks native/cross Libtool auxiliary selection
and executes C/C++ generators through the real configure environment. It
also rejects missing compiler exports and invalid compiler paths.
The separate `tests/pkg-add-sysroot.sh` compares original and repaired host
package tools. It checks replacement, same-version reinstall, shared-directory
ownership, partial-extraction rollback and native behavior.
`tests/pkg-deinstall-sysroot.py PKGTOOLS_SBIN NEW_WORK --bmake BMAKE`
runs the actual cross deinstall make rule with isolated data packages.
The rule passes a logical database and prefix separately from DESTDIR.
The regression reproduces stale ownership with the original rule, then checks
payload, package records, ownership keys and replacement with the repair.
It also checks unchanged native flags and dependency protection. Use the
patched native package tools described above; no force flags are used.
The separate `tests/pkg-admin-destdir.sh ORIGINAL_PKG_ADMIN FIXED_PKG_ADMIN NEW_WORK`
checks `pkg_admin rebuild` and `add` against a staged tree. It verifies that
file checks use DESTDIR while B-tree keys retain target paths.
`tests/pkg-admin-check-stage.py --pkg-admin PKG_ADMIN --work-dir WORK`
checks `pkg_admin -P ... check` through staged absolute and relative symlinks,
including directory links, checksum failures, loops and host-only targets.
The cross package tools also carry the OS replacement dry-run repair from
EmberBSD `c22fa34ebe0`. A successful simulated deletion returns zero. Real
deletion results and metadata errors retain their original return values.
Run `python3 -B tests/pkg-add-dryrun.py --sdk-source SDK --source PERFORM_C
--work NEW_WORK` from this profile to check both complete source functions.
The fixture adapts the OS contract for alternate-root script selection.
It checks 69 cases, including all `Fake`, `Destdir` and `NoInstall` combinations.
Use `--extract-only` for separate target compilation and analysis. Use
`--compiler` and repeated `--cflag=FLAG` options for native memory checks.
The test uses private metadata directories. It launches no package tools.
A passing source fixture does not qualify an installed package transaction.

These scripts print their required positional arguments when called without
arguments. Set `BMAKE` to the host bootstrap BSD make.

Target acceptance scripts in this directory require a new output directory:

- `run-pkgconf-tests.sh`: upstream API binaries and CLI fixtures, plus an
  installed C API consumer built with the selected GCC16.
- `run-m4-tests.sh`: upstream manual examples, stack-overflow test and Info
  registration through the installed package.
- `run-libtool-tests.sh`: C11/C++20 shared and static consumers, exceptions,
  actual runtime linkage, libtoolize, shlibtool and uninstall.
- `run-binutils-tests.sh`: GNU assembler/linker and archive consumers,
  DWARF5/64, split debug information, stripping, C++ DSO exceptions,
  GNU CTF and unresolved-symbol errors; see [Binutils](../../binutils.md).
- `run-python-tests.sh`: installed C/C++ consumers, extension loading,
  build-details agreement and focused upstream Python suites.
- `run-meson-tests.sh`: installed Meson/Ninja with Python314, explicit GCC16
  and Binutils; C/C++ shared/static libraries, Python embedding,
  incremental builds, error propagation, browse interpreter and installed RPATH.
  Pass exact `devel/meson`, `devel/ninja-build` and `devel/binutils` names.
  These target-native packages are absent from the retained ROS target graph,
  so query their names with the selected host `bmake` under NetBSD target
  settings. The runner checks all three exact installed package names.

Prepare that file from the retained state and selected tools:

```sh
: > /absolute/tool-selection
for PKGPATH in devel/meson devel/ninja-build devel/binutils; do
  PKGNAME=$("$BMAKE" -m "$HOST_PREFIX/share/mk" \
    MAKECONF="$MAKECONF" OPSYS=NetBSD USE_CROSS_COMPILE=no MACHINE_ARCH=aarch64 \
    -C "$PKGSRC/$PKGPATH" show-var VARNAME=PKGNAME)
  printf '%s %s\n' "$PKGPATH" "$PKGNAME" >> /absolute/tool-selection
done
sh profiles/common-build-tools/cross/run-meson-tests.sh \
  /absolute/new-results /absolute/tool-selection
```

The Meson check retains `werror=true`. Base ld 2.42 emits compatibility
warnings for unused libc/libm symbols and fails the shared-library link;
installed GNU ld 2.47 passes the same object and flags. The test selects
current GNU as/ld through GCC specs; GCC's bootstrap defaults and collect2/LTO
remain separate migration gates. The upstream `unittests.internaltests`
group also runs in the VM with Python314; see [the validation record](../validation.md).

Pkgconf builds its test binaries as upstream `noinst_PROGRAMS` during `all`.
Copy the actual `WRKSRC/.libs/test-api-*` and `.libs/test-runner` ELF files;
the similarly named files in WRKSRC itself are host Libtool shell wrappers.
Copy pristine upstream `tests/` and `t/` directories separately from those
cross-built binaries. For GNU M4, transfer upstream `checks/` and `examples/`.
On macOS, create transfer archives with
`COPYFILE_DISABLE=1 tar --no-xattrs --exclude '._*' ...`; AppleDouble files
otherwise become unintended test inputs on NetBSD. Do not count a host
execution or version string as target acceptance. The [Libtool record](../../libtool.md)
explains source regeneration and target script conversion.
