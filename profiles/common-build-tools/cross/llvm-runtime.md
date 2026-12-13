# LLVM runtime and target SDK packages

NetBSD cross builds for AArch64 and amd64 produce two ordinary source packages:

| Package | Payload |
| --- | --- |
| `llvm-23.1.7` | Shared libLLVM, libLTO and libRemarks, their aliases and the upstream license notice. |
| `llvm-devel-23.1.7` | Target tools, headers, static archives, CMake exports, test support and host llvm-config metadata. Requires the exact runtime package. |

The runtime keeps the original name for dependency and vulnerability matching.
The SDK requires the matching runtime revision listed above. Its direct
Python dependency supplies the installed Python scripts.
Both cross roles use native Python tools without Python C API build flags.
Their lit buildlink role supplies build/test scripts without target RPATHs.
The SDK retains explicit Python/lit runtime dependencies and conflicts with
that earlier package. Native LLVM keeps its complete manifest
and package identity. The separate SDK requires a NetBSD cross build.

The target `llvm-config` locates headers and libraries from its installed prefix.

Both recipes use the same LLVM 23.1.7 archive, patches and source component.
With the default `CROSS_BULK_SHARED_BUILD=yes`, cross-bulk retains the runtime
producer's full installation stage and reuses it for the devel package when
both roles have matching compilation inputs. This compiles LLVM once and
copies the two partitions into separate package stages. A cached runtime
without that same-run full stage, or differing inputs, uses an ordinary
independent SDK build. All normal and experimental backend defaults, RTTI,
shared LLVM and installed gtest support remain unchanged. Selecting only
the runtime reduces installed size; it does not reduce the LLVM build itself.

Normal pkgsrc expands the full, runtime and SDK PLISTs. The partitions must be
disjoint and cover the complete manifest. The selector checks every staged
file before pruning. Missing, unknown, duplicate and unsafe paths fail.
Link resolution also rejects absolute, escaping, cyclic, missing and dangling
partition targets. Runtime links cannot traverse SDK files. SDK links can use
runtime files through the exact dependency. Selected bytes, modes and symlinks
remain unchanged. Ordinary package checks
run after selection. Do not filter completed archives or edit PROVIDES.

The runtime owns the license notice under `include/llvm/Support`. It does not
own headers. Python and lit remain build prerequisites for the runtime recipe.
The SDK retains their installed tool dependencies. The existing DSO dependencies
remain normal buildlink dependencies, including builtin zlib when selected.
Actual packaged REQUIRES and target ELF closure remain release gates.

`lang/llvm/buildlink3.mk` keeps runtime as a normal dependency and includes
`llvm-devel` with `BUILDLINK_DEPMETHOD=build`. Install both packages in the
build-host target sysroot. Keep native generators separate. The desktop
package-set auditor rejects an LLVM SDK, the old monolith, or an LLVM runtime
with missing or additional payload. It accepts only the prepared runtime
identity. A future LLVM update must update this explicit policy.

## Repeated cross configuration

Pkgsrc supplies `CC` and `CXX` in `CONFIGURE_ENV`. Let CMake resolve them instead
of passing bare compiler names with `-D`. Set `CMAKE_CXX_LINK_FLAGS:STRING` to
the exact ordered `LDFLAGS` value.

Set both `LLVM_HOST_TRIPLE` and `LLVM_DEFAULT_TARGET_TRIPLE` to
`MACHINE_GNU_PLATFORM`. Otherwise LLVM can retain the Darwin build host's
default triple in target-generated metadata. `tests/llvm-cross.sh` checks both
typed cross arguments and the ordinary host-generator dependency.

On a Darwin host, a bounded GCC16 cross fixture for NetBSD/AArch64 reproduces
the old compiler cache churn. The corrected recipe arguments keep the typed
compiler cache, compile database, link commands and ordered flags stable across
two configures. The second build invokes no compiler or linker. Object and ELF
bytes stay equal.

Both configures must use the same post-barrier pkgsrc contract. A pre-barrier
negative query loses exactly `-L/usr/lib -Wl,-R/usr/lib -L/usr/pkg/lib -Wl,-R/usr/pkg/lib`.
The strict ordered-flag check rejects that change. No build follows the negative
configuration.

The actual child linker is GNU ld 2.42. This fixture does not qualify Binutils
2.47, a full LLVM build, an installed target runtime or an SDK. It does not
execute target programs.

## Source packaging checks

Use the real exported pkgsrc tree and native pkgtools. The native manifest
query requires installed native libxml2 option metadata. All writable recipe
copies, objects, package archives and databases stay in the new test directory.
The test creates its own minimal cross-root header fixture for metadata and
install-hook checks; it does not require or write to an SDK sysroot.
If the selected native pkgtools live outside the host prefix, set
`HOST_PKGTOOLS_BIN` to their absolute directory.

```sh
export EMBERBSD_SDK_SOURCE=/absolute/EmberBSD-SDK
python3 -B profiles/common-build-tools/tests/llvm-package-split.py \
    /absolute/exported-pkgsrc /absolute/native-prefix \
    /absolute/cross-tools /absolute/new-split-check
python3 -B profiles/common-build-tools/tests/llvm-package-lifecycle.py \
    /absolute/native-prefix /absolute/new-split-check /absolute/new-lifecycle
python3 -B profiles/common-build-tools/tests/llvm-stage-links.py \
    pkgsrc/lang/llvm/files/select-package-stage.py \
    /absolute/new-link-check
EMBERBSD_SDK_SOURCE=/absolute/EmberBSD-SDK \
BSDTAR=/absolute/bsdtar python3 -B probes/plasma-mobile/toolkit/tests/package-set-llvm.py \
    /absolute/native-prefix /absolute/new-policy-check
```

These checks use real bmake, stage-selection targets and pkgtools. Payloads
are labelled text fixtures with representative DSO aliases. They establish
manifest selection, dependency roles, archive policy and private package
lifecycle behavior. They do not compile LLVM or execute target programs.

The [Linux/AArch64 split-package acceptance](llvm-linux-aarch64.md) now passes
both real builds, complete package checks, installed payload/ELF closure,
C API/bitcode, four default ORC JITLink lifecycles and ordinary runtime
removal/reinstallation in E34 VM. The accepted native metadata helper agrees
with all 16 target query groups and passes sealing/integrity checks.
The [Mesa26 consumer](../../common-graphics/cross/mesa-linux-aarch64.md) passes
full packaging, installed llvmpipe rendering, all 39 target invocations and
normal package removal/reinstallation on this stack.

Cross-bulk reuses verified package archives and can share a fresh complete
stage between `lang/llvm` and `lang/llvm-devel` when their resolved build
inputs match. Otherwise it performs the ordinary package builds. The shared
stage eligibility and lifecycle are checked by
`scripts/tests/cross-bulk-llvm-shared-stage.sh`.
