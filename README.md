# EmberBSD Ports

Source build recipes, portability patches and build probes for
[EmberBSD](https://github.com/oxtech-ember/EmberBSD).

Sources are downloaded from their original upstream locations and verified
against pinned hashes. This repository carries our recipes and patches,
with their provenance and validation limits. It does not mirror source
archives or store generated binaries.

Read the [EmberBSD Developer Guide](https://github.com/oxtech-ember/EmberBSD-Docs/blob/main/modules/ports.md)
for package ownership, shared dependencies and the build model.

## Purpose

Ports supplies the native dependencies used by EmberBSD applications and
examples. It owns the delta over pkgsrc: package recipes, portability patches,
source provenance, shared dependency profiles and reproducible build probes.
Kernel changes belong in EmberBSD; application demonstrations belong in
Examples. A source probe remains experimental until packaging and the intended
runtime behavior are validated.

Select explicit `PKGPATH` roots for each requested target/ABI package set. The
existing cross-bulk graph expands their target and native dependencies. The
complete exported recipe catalog is not a request to build every package.
Configuration profiles set shared build policy; package groups refer to common
versionless roots and do not define another recipe, resolver, cache, or prefix.

## Host prerequisites

Cross builds with Clang compile through `ccache` from the native host prefix and
fail when it is missing. `ember-sdk install --set sdk-c` installs it with the
host Clang; repeat that command on an existing host. The first build after
this change rebuilds once, because the recipe digest includes the cross
`mk.conf`. See [ccache](profiles/common-build-tools/cross/docs/shared-builds.md#ccache).

## Current contents

- [Package selection](docs/package-selection.md): versionless package-set
  roots feed the SDK selection frontend and the existing locked cross-bulk
  dependency/build controller.

- [Codex-operated Ports update plans](docs/update-ports.md): native pkgsrc
  metadata exports host and target dependency roles to the shared Python SDK.
  Input locks, changed packages, ordering, and evidence checks support existing
  producers. Subprocess contracts and a real native graph pass; complete cross
  graph and package-build acceptance remain separate.

- [Flex epsilon-closure repair](probes/flex-nfa/README.md): a bounded
  worklist replaces recursive generator traversal. The ordinary native
  GCC16 package, all 114 upstream tests and installed scanner consumers pass.
  Instrumented memory execution and cross-package checks remain unverified.

- [Vala nullable array copies](profiles/common-build-tools/cross/vala.md):
  the common generator reserves the NULL terminator for nullable value types.
  Paired GCC16 host regressions pass the upstream C golden-file comparisons
  and runtime checks after the repair. A separate D-Bus test change preserves descriptor
  exhaustion and both assertions. Target package acceptance remains pending.

- [Electron GN cross inputs](probes/electron/README.md#gn-and-c-target-inputs):
  production GN regressions preserve explicit NetBSD target readelf selection
  and target pkgsrc metadata. Target and host assembler flags stay separate;
  unset flags and ordinary metadata arguments remain unchanged. Focused GCC16
  production checks cover the pinned libc++ recursion and Perfetto warning
  fixes with diagnostics enabled.
  Electron 45.2.1 amd64 cross-build and pkgsrc package lifecycle have passed;
  target execution and application acceptance remain pending.

- [libxslt RVT ownership candidate](profiles/development-toolchain/libxslt-security.md):
  isolated GCC16 builds preserve public symbols and pass 747 upstream tests
  plus twelve API cases, eleven ownership/header checks and fourteen fresh-document
  checks. The carried proposal
  includes release-wrapper and allocation-ownership corrections. Paired libxml2
  mitigation, package integration and memory checks retain explicit boundaries.
  Vulnerability checks remain enabled.

- [GNU sed UTF-8 state initialization](profiles/development-toolchain/gsed.md):
  complete opaque-state initialization fixes native GCC15+ union behavior.
  Native GCC16 execution and all sed/Gnulib suites pass; package integration
  and dynamic memory checks remain separate.

- [Package replacement preflight](profiles/common-build-tools/cross/docs/acceptance.md#acceptance):
  cross package tools retain successful dry runs and real deletion failures.
  The source contract checks metadata ownership and alternate-root script
  selection. Installed update acceptance remains separate.

- [GCC16 cross TLS ABI checks](profiles/development-toolchain/cross-tls.md):
  runtime verification requires the native `std::call_once` TLS exports.
  Real AArch64 configure and object regressions pass on Debian 13.
  Earlier non-TLS consumers require a coherent rebuild.

- [ARMv7 DSP cross staging](probes/dsp/README.md#armv7-gcc16-cross-build):
  GCC16 builds the common FFTW float/double and liquid-dsp shared libraries
  for EmberBSD earmv7hf. Host guards, causal FFTW-selection checks and
  hard-float ELF checks pass. Installed target execution and physical radio
  integration remain separate acceptance gates.
- [ICU runtime and target SDK](profiles/common-build-tools/cross/icu.md):
  complete GCC16 AArch64 packages split runtime libraries and user commands
  from generators and build interfaces. Installed Unicode conversion,
  collation, host-generated resources and the C API pass in EmberBSD,
  including normal runtime removal/reinstallation. All 274 SDK entries match.
- [MIT Kerberos for GUI printing](profiles/common-graphics/cross/mit-krb5.md):
  current 1.22.2nb6 packages retain thread-safe GSS clients and explicit
  runtime/SDK roles. Ordinary amd64 packages, host-sysroot installation and
  bounded staged API/loader checks pass on physical NetBSD11. Earlier native
  and AArch64 checks retain their scope. Realm and CUPS acceptance remain pending.
- [Boost cross build roles](profiles/common-build-tools/cross/boost.md):
  native b2 retains the canonical 1.92.0 libraries and selects NetBSD,
  target GCC16 tools and ABI properties explicitly. Native and complete
  AArch64 packages pass, including ICU build integration. The API consumer
  passes against the installed package in a clean NetBSD 11.0 AArch64 VM;
  complete KiCad acceptance remains a separate gate.

- [GCC16 NetBSD cross math capabilities](profiles/development-toolchain/cross-math.md):
  checked target declarations and libm links provide C++ math imports for the
  complete standard modules. The source regression retains missing-input
  refusals. Installed package and target module execution remain separate gates.

- [Common libspnav 1.2](profiles/common-graphics/cross/libspnav.md): full
  native/AArch64 GCC16 packages retain Unix and X11/Magellan interfaces.
  Real native socket lifecycles pass strict memory checks after causal queue
  and descriptor-zero repairs. Installed EmberBSD clients pass five socket
  contracts under an ordinary user, plus package removal and reinstallation.
  Physical input and X11 display acceptance remain pending.
- [DNS-SD package cross build](profiles/common-build-tools/cross/mdns-build-tools.md):
  current Apple mDNSResponder 2881.120.11 retains its complete package with
  corrected platform and generator selection. Native/AArch64 GCC16 packages
  and 518 native and installed AArch64 API cases pass. Native API and socket
  regressions pass strict memory checks. Network discovery and CUPS service
  integration remain pending.
- [Common SWIG 4.5.1](profiles/common-build-tools/cross/swig.md): the full
  native GCC16 package verifies all 846 files and the upstream Python 3.15
  example. A causal CCache repair preserves compiler fallback with closed
  stderr. Strict memory findings, target packaging and KiCad bindings remain
  separate acceptance work.
- [KiCad application source](probes/kicad/application/README.md): the 10.0.8
  source archive matches pkgsrc distinfo; all five portability patches apply
  with zero fuzz and retain QA, IPC, demos and API sources. GCC16 compile and
  runtime receipts below use 10.0.7 and remain historical. Full 10.0.8
  configuration, package and CAD workflows remain pending.
- [Common ncurses 6.6nb3](profiles/common-build-tools/cross/ncurses-native-headers.md):
  native generators retain native headers and produce the target terminfo
  layout. Full GCC16 AArch64 packaging, installed readback and `infocmp`
  acceptance pass. Numeric boundary probes and paired UBSan trap checks
  validate the reader repair. GUI, leak and complete KiCad checks remain separate.
- [Common OCCT 8.0.1](profiles/common-graphics/cross/occt.md): the complete
  GCC16 AArch64 package passes normal checks and exact readback of all 7,906
  installed payload entries. All 68 libraries retain the full default modules,
  Draw and Tcl/Tk. Shell and CMake metadata retain no producer paths. Earlier
  focused core and stack-trace VM checks keep their separate scope. Installed
  STEP geometry, Draw display and full KiCad acceptance remain pending.
- [Common Eigen 5.0.1](profiles/common-graphics/cross/eigen.md): the existing
  provider retains its CMake/header interfaces and full companion libraries.
  GCC16 AArch64 packaging verifies all 613 entries; four selected native
  and installed EmberBSD numerical checks pass. Normal package removal and
  reinstallation preserve the verified ownership boundary.
- [fmt 12.2.0](profiles/common-graphics/cross/fmtlib.md): the current common
  C++ formatting provider cross-builds with GCC16 for AArch64 NetBSD. The
  exported CMake target links a target consumer and the staged 24-entry PLIST
  matches exactly. Native ASan/UBSan checks pass; package lifecycle and target
  execution remain pending.
- [Installed GUI/CAD APIs](profiles/common-graphics/cross/gui-cad-api/README.md):
  GCC16 AArch64 consumers verify GLU concave tessellation, Cairo image and
  document output, and GLM numerical transforms through its installed CMake
  target. The EmberBSD VM checks exact results and canonical runtime providers.
  GLEW's separate EGL diagnostic retains its missing-GLX-display failure;
  KiCad 10.0.8 uses GLAD. Complete CAD and display sessions remain pending.
- [JBIG-KIT 2.2nb1](profiles/common-graphics/cross/jbigkit.md): the common provider
  keeps both libraries and all four image tools. Ordinary GCC16 native and
  AArch64 packages pass package checks; native upstream tests and installed
  library memory checks pass. Fourteen installed CLI memory/image cases also pass.
  Target execution and TIFF integration remain pending.
- [Current spellchecking sources](profiles/common-graphics/cross/hunspell.md):
  shared Hunspell 1.7.5 and the 2026.02.25 US dictionary retain their upstream
  data interface and notices. Source checks pass; target package and runtime
  acceptance remain separate.
- [Libproxy curl option types](profiles/common-graphics/cross/libproxy.md):
  the common 0.5.12nb5 recipe preserves its option values and uses the required
  variadic `long` types. Actual-source GCC16 and focused native sanitizer checks
  pass; installed target acceptance remains separate.
- [wxWidgets and WebKit sources](profiles/common-graphics/cross/wxwebkit.md):
  stable wxWidgets 3.2.12 and paired WebKitGTK 2.54.1 recipes retain WebView,
  media and OpenGL. Native generator routing, actual GCC16 target link checks
  and focused native Skia memory checks pass. The rebuilt Skia locale contract
  passes in EmberBSD with installed GCC16 runtime nb3. Full WebKit packages
  and GUI integration remain pending.
- [Maintained FreeImage sources](profiles/common-graphics/cross/freeimage.md):
  FreeImage/FreeImagePlus 3.19.25 and LibRaw 0.22.2 retain common codecs for
  OCCT. Focused native half, unaligned pixel-copy and lossless JPEG coefficient
  checks pass. Complete AArch64 packages pass nine upstream image tests and
  the original C++ wrapper test in the installed VM. KiCad integration remains pending.
- [RapidJSON with GCC16](profiles/common-graphics/cross/rapidjson.md): the common
  current snapshot retains its header APIs, examples and strict unit/performance
  builds. Source repairs cover external pointer tokens and shared pool ownership.
  Ordinary native/AArch64 packages, 471 native unit tests and strict Memcheck
  pass. Installed target execution remains pending.
- [OpenEXR and OpenJPH](profiles/common-graphics/cross/openexr.md): current
  3.5.2 and 0.32.0 providers retain shared libraries, tools and system codecs.
  Ordinary GCC16 native/AArch64 packages pass static payload checks. Native
  image round trips, focused strict memory checks and all 147 OpenEXR tests
  pass. Target codec/API checks and normal package removal/reinstallation pass.
- [KiCad IPC transport](probes/kicad/nng/README.md): GCC16 amd64 consumers
  pass all 25 NNG REQ0/REP0 checks and wrong-reply/UBSan trap controls with
  source-built SDK DSOs under UID 0 on an existing NetBSD 11 kernel.
  Library instrumentation, Valgrind and complete KiCad acceptance remain separate.
- [KiCad protobuf prerequisites](probes/kicad/protobuf/README.md): protobuf
  36.2 and Abseil 20260817.0 build with native GCC16 and shared zlib 1.3.2.
  Four allocation-failure controls reproduce upstream UPB defects and pass
  after repair. The installed C++ API passes fourteen checks, including gzip.
  Matching code generation retains its output and error behavior. Documented
  process-lifetime exceptions keep the original CLI's memory failures visible.
  The same C++ and UPB contracts pass in the AArch64 E34 guest with the
  GCC16-built shared-library closure. The ordinary runtime package also passes
  both contracts, all payload checks and normal removal/reinstallation.
  Complete KiCad integration remains pending.
  The [common Abseil recipe](profiles/common-build-tools/cross/protobuf.md)
  repairs NetBSD stack traces. Its ordinary AArch64 package passes two installed
  SDK consumers, all 816 payload checks and removal/reinstallation.
  Cross protobuf recipes separate runtime libraries from target generators and
  SDK files. Their source ownership checks preserve the full native package.
  Both packages pass normal checks, all 353 installed SDK payload entries and
  two GCC16 consumer links. Actual KiCad API generation preserves all schema
  bytes; its scoped system-macro repair passes native and target contracts.
  Common CMake discovery now prefers selected package dependencies over base
  namesakes; GCC16 zlib discovery/link controls preserve native behavior.
- [KiCad SPICE prerequisites](probes/kicad/ngspice/README.md): ngspice 47
  source repairs retain the shared C API, XSPICE, OpenMP, FFTW and Readline.
  Native numerical and causal ownership checks pass. Raw memory reports
  retain process-lifetime allocations. Ordinary GCC16 AArch64 packages pass
  installed API18, CLI, the KiCad-exported divider, OpenMP worker activation
  and removal/reinstallation checks. A separate GCC16 target regression repairs
  the configure-time memory-query selection; revision-1 package acceptance
  and complete KiCad application execution remain pending.
  The common [Libtool runtime-path repair](profiles/common-build-tools/cross/libtool-runtime-paths.md)
  passes a real GCC16 C++ library regression for target RPATH and `.la` metadata.
- [FFTW and terminal dependencies](profiles/common-build-tools/cross/docs/gcc16-installed-packages.md#installed-fftw-readline-and-ncurses):
  ordinary GCC16 packages pass AArch64 VM Fourier, Readline input/history,
  PTY editing and removal/reinstallation checks. FFTW covers double/float
  with pthread/OpenMP. Installed ncurses terminfo files and aliases match
  the package and SDK. Libtool metadata portability and full KiCad integration
  remain pending.
- [Robotics and ROS 2](profiles/robotics/README.md): Zenoh-Pico 1.10.1
  native package and tests verified; the Examples C controller exchanges
  typed commands and telemetry with ROS 2 Jazzy, including reconnect checks.
- [Common development toolchain](profiles/development-toolchain/README.md):
  GCC 16.2.0 builds in the AArch64 VM and runs there and on physical Zero 3W,
  passing C11/C++20 threads, TLS and shared-library runtime checks. A
  [host GMP regression](profiles/development-toolchain/cross/README.md)
  retains original/fixed runtime diagnostics and independently rejects all
  three incorrect variadic argument types against the pinned source.
  The full upstream
  suite exposes platform compatibility failures; a tested upstream backport
  repairs TSVC allocation on NetBSD. The common package MAKECONF now selects
  the prepared compiler after native-GCC bootstrap; actual pkgsrc wrapper and
  installed-consumer checks pass on Zero 3W with current MPFR/MPC/libxml2.
  The repaired nb1 package passes installed module export/import/link/run
  without a private frontend, and reversible board login/SSH and pkgsrc
  defaults select it. The [cross-compiler recipe](profiles/development-toolchain/cross/README.md)
  builds GCC16 on Apple Silicon macOS; cross-built C/C++20 consumers run on
  Zero 3W with its installed GCC16 runtime. Its installed tool-search layout
  also passes split-DWARF generation without an `objcopy` path override.
  Relocated amd64 binutils also retain 67 default linker scripts and pass
  a real secondary-emulation standalone link; OS boot remains separate.
  The recipe's `--kernel` mode prepares frontends without a userland sysroot;
  application mode retains target headers/runtime. The Linux GCC16 path also
  builds the full kernel, four modules, and three DTBs; all portable contracts
  and artifact checksums pass. See the [OS build evidence](https://github.com/oxtech-ember/EmberBSD/blob/main/tools/docs/cross-build.md#linux-gcc16).
  Boot acceptance remains separate.
  The separate [firmware entry point](profiles/development-toolchain/cross/firmware.md)
  selects `arm-none-eabi` C frontends for Cortex-M4 Thumb objects without a
  runtime or sysroot. Host orchestration checks pass; real toolchain and
  firmware execution acceptance remain separate.
  The explicit amd64 target builds the POSIX application compiler on macOS
  arm64. Its [runtime-only nb6 package](profiles/development-toolchain/runtime/README.md#amd64-installed-acceptance)
  passes installation, removal/reinstallation and C11/C++20, TLS, DSO,
  OpenMP and generic atomic contracts on EmberBSD 11.0 amd64.
  The runtime bootstrap and
  [runtime-only package](profiles/development-toolchain/runtime/README.md)
  keep compilers out of application images. Host package creation and isolated
  installation pass for synthetic amd64 and AArch64 runtime fixtures with
  native pkgtools. Target triplet, ELF and package architecture must agree.
  The [existing-compiler runtime mode](profiles/development-toolchain/bootstrap/external-compiler.md)
  adds audited GCC16 support metadata without installing a new compiler prefix.
  Input, dispatcher and package-receipt fixtures pass; a real runtime build and
  installed provider ownership remain separate checks.
  A [fresh libstdc++ helper](profiles/development-toolchain/bootstrap/libstdcxx.md)
  builds the NetBSD locale repair with explicit inherited-component checks
  and retains all 6,190 defined dynamic symbol identities.
  The [RELRO relink](profiles/development-toolchain/bootstrap/relro.md) reproduces
  three original AArch64 runtime DSOs byte-for-byte, then passes ABI and stock
  RELRO checks. The ordinary AArch64 nb3 package passes all pkgsrc gates,
  coordinated SDK migration and an installed upgrade in the verified E34 VM.
  Plain/LTO thread, TLS, OpenMP and large atomic checks pass, together with
  C11/C++20 DSO exceptions. The nb3 removal/reinstallation check remains pending.
  The [NetBSD C++ locale repair](profiles/development-toolchain/locale.md)
  preserves configured numeric conversion behavior without changing the process
  locale. Installed plain/LTO locale workers and the rebuilt Skia contract pass.
  Desktop acceptance, common Qt rebuilding and full-image
  integration remain separate checks.
  [GDB 18.1nb1](profiles/development-toolchain/gdb/README.md) is cross-built and
  installed in the AArch64 VM, with split/supplementary DWARF, Unicode and
  live register/signal-unwinding checks. Its [pkgsrc recipe](profiles/development-toolchain/gdb/package.md)
  replaces `devel/gdb` and adds zstd, bounded DWARF procedure calls and
  current location-list handling. Its 72 entry-value checks cover arithmetic,
  reconstructed registers, typed float/SIMD values and unavailable history. The OS-owned
  [development image](https://github.com/oxtech-ember/EmberBSD/tree/main/ember/image)
  passes offline package installation and live split-DWARF32/64 debugging
  after a normal AArch64 VM reboot;
  the [expanded matrix](profiles/development-toolchain/gdb/dwarf-variants.md)
  records 32 format cases, 24 expression cases and 14 agent-compiler checks.
  The common [LLVM 23.1.2nb1 package](profiles/common-build-tools/cross/llvm-dwp-tests.md)
  creates and repacks mixed DWARF32/64 DWP files, including type units and
  shared indexed tables. Its installed tool passes 104 cases with live GDB
  values; existing C API, bitcode and ORC JIT consumers still pass.
- [attr 2.6.0](probes/plasma-mobile/toolkit/tests/attr/README.md): complete cross
  package, retained libattr ABI and corrected public headers/manual aliases.
  The installed package passes libattr, recursive CLI and nofollow checks on a
  separate CM5 FFS2ea fixture after the OS listxattr fix. Other filesystems
  require their own extended-attribute support.
- [Current common build tools](profiles/common-build-tools/README.md):
  [Mac cross packages](profiles/common-build-tools/cross/README.md) for
  pkgconf 3.0.7, GNU M4 1.4.21, Libtool 2.6.2 and
  [Binutils 2.47nb1](profiles/common-build-tools/binutils.md) pass ordinary package checks
  and installed AArch64 VM consumers with GCC16. Cross metadata, package
  replacement and rollback have regression checks. Native Darwin M4 and gzip
  bootstrap packages retain their release manuals.
  Gzip phase checks cover cached tool selection and Info registration.
  Native CMake bootstrap uses its selected build shell outside the installed
  prefix. Generation and recipe execution pass; installed shell selection
  retains its missing-provider check.
  The [pkg-config sysroot check](profiles/common-build-tools/cross/pkgconfig.md)
  verifies actual GCC16/CMake target links and unchanged native discovery. The
  [host cross-Libtool dispatcher](profiles/common-build-tools/libtool.md)
  now selects its target configuration; its nb1 package and installed checks pass.
  Linux native-generator checks also retain the GCC16 host compiler and
  binutils under the target wrapper PATH, including ncurses' actual probe.
  The RELRO regression still rejects unprotected target ELF libraries.
  [Gettext 1.0 localization checks](profiles/common-build-tools/tests/gettext-runtime/README.md)
  pass 27 installed CM5 cases, including the Fcitx translation function.
  The autopoint archive test explicitly skips without target Autoconf.
  Binutils has a verified DWARF32/64 line-table repair. The GCC16 AArch64
  cross recipe now selects Ports Binutils 2.47 by default; C/C++ collect2/LTO
  links pass. The installed native GCC package still selects base as/ld.
  [Python 3.15 host preparation](profiles/common-build-tools/python.md) now
  fixes GCC16 constant-expression use and verifies Linux pkgsrc loader naming.
  Selected native suites pass; target 3.15 execution remains pending.
  [Python 3.14.8](profiles/common-build-tools/python.md) also cross-builds and
  passes installed C/C++ embedding, extension loading and 21 upstream suites
  on the AArch64 VM. Meson 1.12.1 and Ninja 1.13.2 cross packages pass
  installed C/C++ builds, Python embedding, incremental/error handling and
  install-RPATH checks with explicit current GNU as/ld. The profile provides
  matching LLVM/Clang/LLD 23.1.4 source
  recipes with upstream lit. Full 23.1.4 package and runtime acceptance remain pending.
  They retain scoped native Clang/GCC16 defaults, strict
  common selection and host source contracts. Cross LLVM configuration pins
  both host and default-target triples to the selected NetBSD GNU triplet;
  `llvm-cross.sh` checks the target arguments and native generator dependency.
  Focused native macro/selection checks cover Python, LLVM family selection
  and real GCC16 config metadata.
  Upstream lit selects the common Python315 provider in native and cross recipes;
  host launcher PASS/XFAIL/FAIL checks pass, while target package acceptance remains separate.
  The complete LLVM23 core package now passes normal packaging and installed
  [C API/bitcode and four ORC JITLink lifecycles](profiles/common-build-tools/cross/llvm-api-tests.md)
  on Zero 3W. Packaged upstream lit passes launcher and PASS/XFAIL/FAIL checks
  in AArch64 UTM. Mesa26 passes installed llvmpipe/ORC acceptance below;
  Full LLVM/Clang/LLD 23.1.3 cross packages pass normal staging checks; LLVM core API/JIT and renewed Mesa acceptance pass on CM5. Installed Clang/LLD execution and the TinyGo consumer remain pending.
  The [Linux/GCC16 runtime and SDK split](profiles/common-build-tools/cross/llvm-linux-aarch64.md)
  passes both full LLVM builds and installed C API/ORC package lifecycle checks
  in E34 VM. Its sealed native metadata helper agrees with all 16 target query
  groups and passes Mesa's production LLVM guards. The resulting
  [Mesa26 package](profiles/common-graphics/cross/mesa-linux-aarch64.md) passes
  installed llvmpipe rendering, all 39 target invocations and package
  removal/reinstallation on this Linux/E34 stack.
- [LLVM metadata host tools](profiles/common-graphics/cross/llvm-config.md):
  Python 3.15 and explicit SDK API1 replace the Ruby build/test/seal chain.
  Darwin builds retain the identical upstream executable and all 16 query groups.
  Owned preflight sessions, integrity refusals and atomic publication pass.
  New amd64 target captures, Linux execution and Mesa acceptance remain separate.
- [Common graphics source packages](profiles/common-graphics/README.md):
  [libudev-bsd render-node discovery](profiles/common-graphics/cross/libudev-render-nodes.md)
  repairs DRM classification for KWin 6.8 with a real-source regression.
  [Native DRM change events](profiles/common-graphics/cross/libudev-drm-change.md)
  preserve the ndevd wire format and pass the KWin `drm_minor` filter in source contracts.
  Native CM5 contracts also pass through a real `SOCK_SEQPACKET` pair.
  Three negative controls reproduce the old parser, filter and record-size failures.
  Live daemon delivery, HDMI hotplug and the compositor remain separate checks.
  A [bounded V3D allocation trace](profiles/common-graphics/cross/v3d-bo-trace.md) supports KWin diagnostics.
  A [fixed-size BO probe](profiles/common-graphics/cross/v3d-bo-alloc.md) checks allocation and release without GPU submission.
  MesaLib 26.2.4nb8 passes installed V3D shader rejection, triangle pixels,
  four EGL lifecycles and all 39 upstream invocations on CM5 with LLVM 23.1.3.
  One internal case skips; nine NIR cases remain disabled.
  The [BO cache mutex repair](profiles/common-graphics/tests/mesa-v3d-cache-mutex/README.md)
  initializes the missing mutex and unwinds creation failures.
  Normal installation verifies all 100 payload entries. The unchanged
  libgallium consumer passes after LLD 23 linking with preserved symbol versions.
  The [Desktop probe](probes/plasma-mobile/toolkit/tests/plasma-desktop/README.md) passes on physical CM5 with V3D and a virtual Wayland output.
  It verifies visible containment pixels, six layout checks over 30 seconds and normal shell exit.
  The unknown-output control rejects the invalid output without creating an image.
  The persistent standard session also passes physical CM5 HDMI and automatic startup as described below. Graphical login and hotplug remain unaccepted.
  Adapted libdrm 2.4.134nb2, Wayland 1.26.0nb1 and wayland-protocols 1.49
  compose the common GCC16/Python315/Meson112/shared LLVM23 profile for EmberBSD/AArch64.
  The AArch64 Mesa package always contains the [PowerVR ICD](profiles/common-graphics/cross/powervr.md).
  It uses these providers and receipt-checked native Mesa generators. On Zero 3W,
  the installed nb5 package passes four native Vulkan enumeration lifecycles,
  four llvmpipe EGL/pixel cycles and 38 upstream invocations. The same nb5
  package passes three native compute cycles on the accepted Zero 3W kernel.
  [Offscreen graphics](profiles/common-graphics/cross/powervr-offscreen.md)
  and accelerated Plasma remain separate steps for A733.
  [Qt offscreen uploads](profiles/common-graphics/cross/qt-bsdfb-vulkan-offscreen.md#host-visible-static-uploads)
  provide an opt-in host-visible static-buffer path. Target compilation and
  compiled ordering guards pass; mixed-render hardware and package lifecycle remain separate.
  Source, export and dependency-selection checks cover X11/Wayland,
  EGL/GBM and V3D/VirGL/softpipe/llvmpipe. The complete core-only libdrm
  payload cross-builds on macOS/GCC16, matches all 26 PLIST entries and passes
  upstream hash, skip-list and exported-symbol checks in AArch64 UTM.
  Cross Wayland recipes now separate runtime libraries from scanner/SDK files.
  Real package metadata and complete-stage partition checks preserve the native
  package. Normal AArch64 runtime/SDK packages verify all 13/23 entries; the
  installed runtime passes 24 upstream ELF invocations before and after normal
  deletion/reinstallation. Native scanner and target symbol checks pass separately.
  The installed [Wayland package](profiles/common-graphics/cross/wayland.md)
  passes all 26 enabled upstream invocations on Zero 3W.
  The full [Mesa package](profiles/common-graphics/cross/mesa-package.md) now
  installs normally and passes four llvmpipe/LLVM23 EGL pixel lifecycles and
  all 37 upstream invocations on Zero 3W; one internal case skips and nine
  NIR cases remain disabled. The [LLVM23.1.3 provider](profiles/common-graphics/cross/mesa-llvm2313.md)
  supports both V3D and llvmpipe; current CM5 nb8 acceptance is described above.
  Same-device PRIME and EGLImage also pass on CM5 after OS lifetime repairs.
  The persistent session passes physical CM5 HDMI. Hotplug and long-duration Plasma stability remain unaccepted.
  The nb2 XCB pkg-config correction preserves
  byte-identical Mesa libraries. Installed [libepoxy](profiles/common-graphics/cross/epoxy.md)
  passes real dispatch through those providers and four pure upstream tests.
  After the common [LLVM23.1.2nb1 revision update](profiles/common-graphics/cross/mesa-runtime-rebind.md),
  fresh Mesa and libepoxy rendering checks pass on Zero 3W; the earlier
  37-test result is retained separately.
  The same Mesa/LLVM providers pass [GBM/PRIME/EGLImage pixel interchange](profiles/common-graphics/cross/gbm.md)
  through native VirtGPU buffers in an isolated AArch64 VM, with verified
  live libraries and explicit llvmpipe rendering.
  [wlroots 0.20.2nb4](profiles/common-graphics/cross/wlroots-package.md) now
  uses this same stack for GLES2 rendering, KMS framebuffer import and
  headless presentation. Four root and four unprivileged lifecycles pass
  all 1024 pixels and preserve renderer buffers after caller GEM_CLOSE.
  Its [DRM/input package](profiles/common-graphics/cross/drm-input.md) also
  presents four verified frames at 1280x800 through a real libseat session
  and enumerates two wscons input devices. All 131 selected dependency checks
  pass in the VM. The same package also passes four [VirGL DRM frames](profiles/common-graphics/cross/wlroots-virgl.md)
  on the paired Metal host. Input events, VT switching, application surfaces
  and a complete accelerated desktop remain unverified.
  A separate [guest VirGL check](profiles/common-graphics/cross/virgl-draw.md)
  passes four offscreen GLES lifecycles with this same Mesa/LLVM package
  stack and the paired ANGLE Metal host on Apple M3.
  Current [text and image dependencies](profiles/common-graphics/cross/labwc-dependencies.md),
  including GLib 2.90.1, Pango 1.58.2, HarfBuzz 14.6.0 and Cairo 1.18.6,
  cross-build with normal package checks. Four installed AArch64 VM cycles
  pass real font selection, text shaping, CPU rasterization and PNG roundtrip,
  with causal negative controls. Installed [desktop support](profiles/common-graphics/cross/desktop-support.md)
  also passes all four libsfdo 0.1.4 upstream tests and a private D-Bus 1.16.2
  session with name ownership, real method replies and error/lifecycle checks.
  [Pixman 0.46.4](profiles/common-graphics/cross/pixman.md) also cross-builds its
  complete default graph with automatic OpenMP test support and AArch64 NEON.
  Its ordinary package checks pass; target test execution remains pending.
  A [Rust 1.99 std-only cross probe](probes/rust-cross-std/README.md) passes
  threads, TLS destructors, unwinding and C-library consumers in AArch64 VM.
  The [shared Rust host recipe and cargo-c](profiles/common-build-tools/rust.md)
  pass macOS installation and native C ABI checks after a Mach-O packaging repair.
  Their [normally installed EmberBSD target std](profiles/common-build-tools/rust-target-std.md)
  also passes those target lifecycles and a Cargo consumer with host proc macros.
  The installed-package helper selects AArch64 or amd64. Host fixtures cover
  both selections; a new amd64 target execution remains pending.
  The [full GI package](profiles/common-graphics/cross/introspection.md) cross-builds
  with real GType discovery and upstream hash/search checks on EmberBSD/CM5.
  Its revision-6 native GCC16 package verifies all 180 entries and passes all
  64 upstream Meson invocations with current setuptools test interception.
  Temporary hash-key leaks are repaired. The revision-6 AArch64 SDK package
  verifies all 180 entries and passes five real GType queries in the E34 VM.
  Matching GLib 2.90.1 metadata now cross-builds all seven GIR/typelib pairs
  and passes four target loading/invocation cycles in the E34 VM and on CM5.
  Current [GdkPixbuf and shared MIME packages](profiles/common-graphics/cross/gdk-pixbuf.md)
  preserve all thirteen raster formats, metadata and thumbnailer payload.
  Four CM5 cycles pass complete and incremental decoding with pixel checks.
  The [sysroot rules](profiles/common-build-tools/cross/sysroot.md) preserve
  fork libc provenance and reject divergent shared-library aliases. The
  pinned-manifest importer verifies OS-owned AArch64 base/comp releases and
  extracts an isolated sysroot for external CI. Compiler packages are separate.
  The [librsvg 2.63.2 consumer](profiles/common-graphics/cross/librsvg.md)
  passes four CM5 CPU cycles with SVG/PNG pixels, dynamic loading, AVIF,
  text and typelib invocation. Its corrected isolated bundle includes
  verified MIME data; this SVG result is CPU rendering.
  The [labwc 0.20.2nb2 package](profiles/common-graphics/cross/labwc.md) now
  cross-builds with SVG, icons, translations and man pages. Its 62 installed
  payload files/links and 80 target ELF files pass inspection.
  Its [VirGL session check](profiles/common-graphics/cross/labwc-session.md)
  passes two sessions on Apple M4/ANGLE Metal: 66 captured EGL frames each,
  real virtual USB input, keyboard-driven window/maximize/restore/fullscreen
  transitions, mouse dragging and clean restart. This does not
  qualify sustained desktop use or physical-board GPU acceleration.

- [Current robotics libraries](probes/robotics-foundations/README.md): native
  OpenCV 5.0.0, Eigen 5.0.1 and gpsd 3.27.5 source probes; installed vision,
  numerical and synthetic GNSS workflows verified on AArch64.
- [Signal processing and IMU estimation](probes/dsp/README.md): liquid-dsp 1.8.3,
  FFTW 3.3.11, VOLK 3.3.0 and Fusion 1.3.3 pass 19 installed AArch64 VM cases.
  They cover filtering, resampling, QPSK, spectra, generic/NEON vector kernels
  and synthetic orientation/bias estimation. Ports preserves the common FFTW,
  source adaptations and pkgsrc patch origins; physical SDR and IMU are unverified.
- [Software radio flowgraphs](probes/gnuradio/README.md): GNU Radio 3.10.12.0
  reuses common FFTW/VOLK/fmt and passes three installed AArch64 VM contracts.
  The [standalone BPSK example](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/robotics/gnuradio-channel)
  recovers 2,048 payload bits through a noisy software channel and measures
  the expected errors without carrier correction. No physical SDR or GUI is required.
- [Offline visual SLAM](probes/orb-slam3/README.md): ORB-SLAM3 v1.0 uses common
  Eigen 5.0.1/OpenCV 5.0.0 through a headless adaptation with worker shutdown,
  cancellation and missing-pose export regressions. Eight installed AArch64 VM
  cases pass. The [RGB-D example](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/robotics/orb-slam3-rgbd)
  tracks 573 TUM fr1/desk pairs with 1.71–1.76 cm translation ATE RMSE in two
  controlled runs. Cameras, IMU fusion, boards and sustained operation are unverified.
- [Factor-graph optimization](probes/gtsam/README.md): GTSAM 4.3.0 now has a
  GCC16 cross package using common Eigen 5.0.1. Installed AArch64 QEMU checks
  pass independently known linear/Pose2 solutions, covariance, errors, eleven
  upstream programs and package removal/reinstallation. The
  [CSV graph example](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/robotics/gtsam-graph)
  uses the shared library. [PCL 1.15.1](probes/pcl/README.md) has GCC16 cross
  packaging with common Eigen/Boost. Installed AArch64 QEMU checks pass known
  voxel centroids, ICP motion, independent CSV, twelve upstream programs and
  all eight package lifecycles. The [point-cloud example](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/robotics/pcl-cloud)
  uses the shared libraries. The expanded thirteen-library PCL profile adds
  MLS surface normals and plane segmentation; fourteen upstream programs pass
  175 tests in the recorded-map package acceptance. [OpenVINS 2.7](probes/openvins/README.md)
  retains a prepared source profile and still needs its navigation acceptance.
- [Recorded RGB-D mapping](probes/rtabmap/README.md): RTAB-Map 0.23.8 has a
  GCC16 cross package with common OpenCV 5.0.0, PCL 1.15.1nb1, GTSAM 4.3.0
  and the common SQLite provider. The [recorded-map example](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/robotics/rtabmap-recorded-map)
  maps twelve TUM RGB-D frames with supplied recorded poses, closes and reopens
  SQLite storage, and exports 10,859 independently checked colored points.
  Installed EmberBSD AArch64 QEMU checks include fourteen package lifecycles,
  persistence/localization, invalid inputs and upstream dependency tests.
  Physical sensors, visual odometry and real-time operation remain unverified.
- [Local trajectory generation](probes/ruckig/README.md),
  [quadratic optimization](probes/osqp/README.md) and
  [motion planning](probes/ompl/README.md): Ruckig 0.19.4 and OSQP 1.0.0 pass
  installed macOS software contracts. Ruckig also has a GCC16 cross package
  with installed numerical contracts, all 15 bounded upstream groups and
  removal/reinstallation verified in EmberBSD AArch64 QEMU. OSQP now has an
  installed GCC16 package with QP/KKT, infeasibility, derivative and real SIGINT
  checks. All three upstream programs and two injected allocation-failure
  regressions pass on AArch64. OMPL 2.0.2 now has a GCC16 cross package with
  common Eigen 5.0.1 and Boost 1.92.0. Installed AArch64 QEMU checks cover an
  independently validated obstacle detour, thirteen upstream programs,
  archive metadata, errors and all four package lifecycles. The
  [CSV path example](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/robotics/ompl-path)
  uses the shared library. Physical collision safety remains unverified.
- [Ethernet SDR source profile](probes/sdr/README.md): SoapySDR 0.8.1,
  libiio 1.0.0, libad9361-iio and SoapyPlutoSDR use a common
  [libxml2 2.15.4 provider](probes/libxml2/README.md). Installed macOS contracts
  cover synthetic IQ, separate contexts, RX errors and loopback transport.
  Native EmberBSD, physical PlutoSky/AD9361 RX and per-call stream deadlines
  remain unverified; the profile includes instructions for continuing on hardware.
- [Robotics and automotive developer tools](probes/robotics-tools/README.md):
  MCAP C++ 2.1.3, AprilTag 3.4.5, dbcppp 3.2.6, iso14229 0.11.0,
  Ceres 2.2.0, BehaviorTree.CPP 4.9.0 and libmodbus 3.2.0 source profiles.
  They provide recording/replay, marker pose, DBC decoding, UDS over ISO-TP,
  nonlinear fitting, asynchronous behavior trees and Modbus TCP/RTU.
  All seven pass 19 installed application cases in an AArch64 VM, including
  error paths. Physical camera, CAN/RS-485, ECU and PLC workflows are unverified.
- [Speech providers](profiles/common-media/speech.md): full Sonic, eSpeak NG,
  Flite and speech-dispatcher cross packages pass CM5 language, PCM and shutdown
  regressions. [Qt TextToSpeech](probes/plasma-mobile/toolkit/tests/qt-speech/README.md)
  passes both installed engines; [KCMUtils](probes/plasma-mobile/toolkit/cross/kcmutils.md)
  passes its generated-settings test. Physical sound and interactive audio integration remain unaccepted.
- [Plasma shell libraries](probes/plasma-mobile/toolkit/cross/libplasma.md):
  complete cross packages pass installed plugin, theme and shared-QML-engine
  checks on CM5. Native KPackage metadata and common Mesa EGL selection are
  retained. Complete virtual-session acceptance is described below.
  [Current Noto fonts](probes/plasma-mobile/toolkit/cross/fonts.md)
  also pass payload, target indexing and Cyrillic/CJK selection checks.
  [ConsoleKit session launching](probes/plasma-mobile/toolkit/cross/desktop-session.md)
  now preserves child failures and passes seven real-daemon cases on CM5.
  [Registration privilege host contracts](probes/plasma-mobile/toolkit/tests/consolekit/privilege.md)
  check root-only parameter overrides and reject child execution after failed registration.
  [NetBSD process snapshot host contracts](probes/plasma-mobile/toolkit/tests/consolekit/process-query.md)
  check complete live records before metadata use; full target compilation awaits cross-built GLib.
  Graphical login and physical-device ownership remain unaccepted.
- [KWin on physical CM5](probes/plasma-mobile/toolkit/cross/cm5-kwin.md):
  KWin 6.8.0nb1 selects OpenGL ES/V3D under a non-root user.
  Desktop 6.8.0 and Workspace 6.8.0nb3 are cross-packaged and installed.
  A 333-package set passes archive, dependency and ELF-provider checks.
  The package-set auditor validates each source archive before copying it.
  Real pkgtools fixtures reject damaged inputs without copying them.
  The shell now passes the [bounded Desktop test](probes/plasma-mobile/toolkit/tests/plasma-desktop/README.md)
  with Mesa nb8: V3D pixels, six layout checks over 30 seconds and normal exit.
  The [Mesa Wayland allocation repair](profiles/common-graphics/tests/mesa-wayland-oom/README.md)
  also retains its actual-source failure/retry checks.
  The installed Qtbase 6.12.0nb2 runtime passes the
  [complete session test](probes/plasma-mobile/toolkit/tests/plasma-session/README.md)
  twice with V3D, Xwayland, Activities, the original five-second query deadline,
  30 seconds of liveness and normal logout. Readiness takes 18.408 and 15.661
  seconds from controller start. BO usage returns to its initial value; recorded
  temperature stays below 58 degrees Celsius without throttling or undervoltage.
  The session runner also provides an explicit DRM diagnostic backend.
  Host controls check its CLI, primary access and fixed 1920x1080 output policy.
  That unmodified public route passes on CM5 with V3D, 30 seconds of liveness
  and normal logout. A separate BO snapshot contains desktop pixels. Graphical
  login, physical input, seat ownership, hotplug, remote display and
  long-duration stability remain unaccepted.
  The opt-in [persistent Plasma service](probes/plasma-mobile/toolkit/service/README.md)
  starts the standard entry for an existing non-root account. The current Qt
  runtime fixes early KDE theme initialization. Physical HDMI desktop and panel,
  atomic DRM/V3D rendering and automatic startup after reboot pass on CM5.
  The optional service recipe uses standard pkgsrc rc.d hooks and defaults
  to disabled. Host package lifecycle checks are separate from target package
  installation acceptance.
  The current xdg-user-dirs 0.20
  cross package passes private-profile checks on CM5.
  [Desktop package preparation](probes/plasma-mobile/toolkit/cross/desktop-package-set.md)
  now includes the Activities service, current Xwayland/libei/basu providers,
  cross XKB paths and repaired native QtDBus generators for KWin's property XML.
  Its auditor rejects stale library providers, self-dependencies and package-managed
  ABI requirements missing from the selected payload before transfer.
  It also rejects serialized host interpreters and helper paths before copying archives.
  Package-set and session-runner host checks pass. The session runner checks the
  system bus before launch and preserves query statuses and phases. The installed
  CM5 virtual-session result above includes normal startup and logout.
  [Current desktop providers](probes/plasma-mobile/toolkit/cross/desktop-providers.md)
  add an SDL3 controller adaptation with eight CM5 cases and a UBSan repeat.
  Core event sounds retain their backends without mandatory GTK. Fcitx5/Qt6
  source candidates replace the compulsory IBus dependency; target input remains unaccepted.
  KIO MTP/audio plugins are installed and linked on CM5. Input prerequisites
  pass 264 UnitTest++ cases and 295 JSON assertions. Enchant passes 434 main
  and 25 Hunspell tests on CM5; full input acceptance remains pending.
- [Plasma volume controls](probes/plasma-mobile/toolkit/cross/plasma-volume.md):
  Plasma PA 6.8.0 and PulseAudioQt 1.9.0 pass seven installed component tests
  and a real QML import on CM5. Physical sound and interactive audio integration
  remain unaccepted.
  [KDE runtime repairs](probes/plasma-mobile/toolkit/tests/runtime-source-contracts/README.md)
  fix the D-Bus wait helper's argc lifetime and error result, and restore KDirWatch's fallback.
  The updated target packages pass four helper cases and 38 KDirWatch cases.
  The nb4 [KDirWatch entry lifecycle patch](probes/plasma-mobile/toolkit/tests/kdirwatch-entries/README.md)
  passes complete native-library tests for child creation, parent removal, and
  repeated missing-file events. Target-package acceptance remains separate.
- [Media and OpenCV videoio](probes/media/README.md): FFmpeg 9.0.2,
  GStreamer 1.28.7 and OpenCV 5.0.0 pass installed file/video pipeline checks
  on AArch64, including both videoio backends, timestamps, seeking, lossless
  output and malformed input. Camera capture and acceleration are unverified.
  The [FFmpeg GCC16 CPU package](profiles/common-media/cross/README.md) also
  passes real package/dependency cycles, exact FFV1 pixels, timestamps, filters
  and PCM samples in AArch64 QEMU. The current XML provider retains its ABI,
  repairs a schema shift and passes target contracts plus native UBSan tests.
  The current [libaom 3.15.2 recipe](profiles/common-media/ffmpeg-runtime.md)
  also passes GCC16 amd64 packaging and a staged NetBSD 11 lossless AV1
  round-trip and malformed-input check. Full codec and GUI acceptance stay separate.
- [H.265 over RTP with FFmpeg and GStreamer](profiles/common-media/rtp/README.md):
  GCC16.2 cross builds pass installed C API checks in AArch64 and AMD64 QEMU.
  Both directions recover from packet loss, duplication, reordering and a blackout.
  A fresh receiver also resumes after closing and rebinding its UDP socket.
  Thirteen real packages pass dependency protection and removal/reinstallation;
  independent captures and pixel checks verify recovery. See the
  [results and limits](profiles/common-media/rtp/results.md).
- [CIX P1 codec prerequisites](profiles/common-media/cix-vpu/README.md):
  GCC16 cross-builds the real FFmpeg M2M backend and GStreamer V4L2 plugin.
  EmberBSD/AArch64 VM checks cover missing-device refusals and repaired
  semaphore cleanup. The native CIX driver and hardware H.265 remain unfinished.
- [Four H.265 streams through Qt Multimedia](profiles/common-media/qt-four-streams/README.md):
  a GCC16 amd64 CPU profile uses Qt 6.12 and the common FFmpeg9 provider.
  The example verifies decoded pixels and reads the actual Qt framebuffer.
  Four 2048×1500, 9 fps inputs pass an installed amd64 VM run in a
  640×480 raster window, including fourteen-package removal/reinstallation.
  See [measurements and validation limits](profiles/common-media/qt-four-streams/results.md).
- [MQTT smart-home foundation](probes/mosquitto/README.md): Mosquitto 2.1.2
  builds with common GCC 16.2, cJSON 1.7.19 and SQLite 3.53.4. Twelve installed
  AArch64 VM cases pass MQTT 3.1.1/5 QoS 0/1/2, authentication/ACL, verified
  TLS and retained-state recovery. Packaging, boot service and other
  smart-home ports remain pending.
- [Command shells](profiles/shells/README.md): dash 0.5.13.5 has a GCC16
  control with current libedit 20260512-3.1 and ncurses 6.6, source repairs,
  terminal tests and memory checks. Static analysis retains inherited
  findings for review. mksh R59c adds allocation and arithmetic repairs,
  a GCC16 control and the upstream regression suite. zsh 5.9.2 is the next
  separate control; target package and ARM64 acceptance remain open.
- [Network diagnostics kit](profiles/network-diagnostics/README.md):
  cross-built CLI capture, analysis and load tools for boards. libpcap
  1.10.7, tcpdump 4.99.6 and iperf3 3.21 install from binary packages on
  Raspberry Pi 5; tcpdump captured live Wi-Fi traffic through BPF without
  kernel drops, and iperf3 measured TCP, reverse TCP and zero-loss UDP
  jitter against a LAN peer. The Wireshark 4.6.8 CLI kit (dumpcap, tshark,
  capinfos, editcap, mergecap) cross-builds with Qt, Lua, HTTP/3 and docs
  disabled; on the board dumpcap passed a three-file ring-buffer capture
  under load and tshark read pcap, pcapng and BTSnoop traces. The native
  `hcisnoop` recorder writes BTSnoop traces from the netbt HCI socket tap
  that Wireshark reads as "Bluetooth HCI H4"; it captured a real controller
  inquiry with correct directions. Stage two's quick batch
  follows on the same board: lldpd advertises the chassis and its LLDP
  frames verify on the wire, arp-scan enumerated the local /24 without
  kernel drops, mtr/fping produce latency and loss reports, and tcpreplay
  4.4.4 replays saved captures with rate control (cross port with C23 and
  POSIX_SHELL fixes). Wi-Fi monitor mode, Lua dissectors and the GUI
  remain separate queue items.
- [Local AI CPU packages](profiles/ai-cpu/README.md): pkgsrc recipes for
  llama.cpp 0.6.0nb1 and whisper.cpp 1.9.5. Linux GCC16 cross compilation,
  target package installation, real llama.cpp text/HTTP generation and Whisper
  WAV transcription pass in an EmberBSD AArch64 QEMU VM. See the
  [Whisper record](profiles/ai-cpu/cross/whisper-validation.md) for exact words,
  JSON timestamps, error contracts and memory checks. Historical native ARM64
  tests have separate validation records.
- [ONNX Runtime CPU API](probes/onnxruntime/README.md): the canonical 1.31.0
  recipe provides a shared C/C++ CPU interface, GCC16 cross-build helpers and
  the common Eigen 5.0.1 provider. Internal build dependencies remain private.
  Installed C/C++ inference, Silero compatibility, 76 selected upstream tests
  and package removal/reinstallation pass in EmberBSD AArch64 QEMU.
  [Validation](probes/onnxruntime/VALIDATION.md) separates installed API checks,
  native memory analysis and EmberBSD AArch64 target execution.
- [ncnn CPU inference](probes/ncnn/README.md): the canonical 20260526 shared
  C/C++ SDK cross-builds with GCC16. Installed CNN inference has independent
  scalar answers, eight unchanged upstream programs, source regressions and
  package removal/reinstallation in EmberBSD AArch64 QEMU. The
  [validation record](probes/ncnn/VALIDATION.md) distinguishes target execution,
  native memory checks, ABI controls and source-analysis limits.
- [CPU inference and audio](probes/ai-engines/README.md): ncnn 20260526,
  RNNoise 0.2 and Silero VAD 6.2.3 use installed C/C++ consumers. The current
  source profile shares the canonical ONNX Runtime 1.31.0 and ncnn profiles
  and patches. The combined native build has not been rerun after this update.
  Historical ONNX Runtime 1.30.0 measurements cover seven native AArch64
  contracts for inference, stream state, speech/silence and invalid inputs.
  Worker affinity has a separate historical check. Microphones and accelerators
  remain unverified.
- [LiteRT and LiteRT-LM](probes/litert/README.md): LiteRT 2.2.0 provides a
  shared C/C++ CPU runtime for `.tflite` models; LiteRT-LM 0.18.0 adds a
  SentencePiece language-model engine. The macOS-to-AArch64 source profile
  passes installed C/C++ numerical/error contracts and real TinyLlama text
  generation on a physical A733 board. Explicit metadata preparation preserves
  the model's weights and tokenizer. These are source builds, without GPU/NPU
  validation; the profile records memory use and model limits.
- [A733 accelerator audit](probes/a733-accelerators/README.md): compiled vendor
  and Mesa feature tables identify the VIP9000 NPU's missing TP path and MMU
  differences. Exact PowerVR firmware is pinned. Native power, clocks and
  firmware bootstrap now pass on Zero 3W. Firmware reports startup and the
  expected BVNC through coherent memory. Native LOGTYPE and MMUCACHE also complete
  with verified return words and queue progress. The checked Mesa compiler
  packet now passes native GPU submission: the guarded store, client queue,
  timeline, and fresh fault checks agree on Zero 3W. This is one diagnostic
  dispatch after a fresh boot. GPU rendering and accelerated Plasma remain unverified.
- [Compass NPU UMD source contracts](probes/compass-umd/README.md): pinned
  upstream descriptor-zero and failure-cleanup fixes pass host/native software
  contracts; public core-count bounds pass 58 native production-extracted cases
  on AArch64/GCC 16.2, with legacy behavior preserved. The complete 27-source
  UMD cross-build and 85 actual no-device API checks also pass on A733.
  Kernel/DMA integration and model execution remain unverified.
- [SQLite and local document retrieval](probes/sqlite/README.md): the common
  recipe selects SQLite 3.54.1. Earlier 3.54.0 installed consumers passed
  FTS5/JSON, transactions, concurrent readers and process-crash/reopen checks.
  Rebuilt 3.54.1 target consumers require separate acceptance.
- [Native Wayland and VirGL build probe](probes/wayland-utm/README.md): pinned
  current Mesa 26.2.4 source adaptation with DSO-lifetime and numeric
  regressions, paired libdrm, wlroots and labwc recipes. Mesa26 headless
  softpipe tests now pass on A733; earlier Mesa21 native KMS/input checks
  remain separate. The installed common Mesa/LLVM package now passes CPU
  rendering, guest VirGL offscreen and DRM presentation acceptance above.
- [UTM VirGL host source adaptations](probes/utm-virgl-host/README.md): the
  accepted upstream size-truncation fix is prepared for UTM's pinned 1.3.0
  renderer. Actual-source macOS/arm64 checks show compiled BASE RED and
  patched GREEN across 23 cases, including ASan/UBSan. Local CREATE patches
  also prevent publication after reported renderer failures and unwind owned
  partial allocations; actual-function macOS/arm64 and sanitizer checks pass.
  A [classic backing ledger](probes/utm-virgl-host/BACKING.md) keeps guest
  mappings alive through renderer detach and every cleanup path, including
  deferred UNREF. Causal ownership checks also pass with `NDEBUG`.
  An opt-in [classic lifecycle barrier](probes/utm-virgl-host/LIFECYCLE.md)
  stops CPU producers before reset/fault revocation and detaches every backing
  before releasing any mapping. Source tests cover display-blocked command
  handoff, query polling and deferred native cleanup.
  [Reported command and fence errors](probes/utm-virgl-host/COMPLETION.md)
  enter that barrier before any failed command can receive success; 683
  source assertions pass in plain, sanitizer and NDEBUG runs.
  [Checked GL/EGL waits](probes/utm-virgl-host/wait-errors.md) distinguish
  pending, signaled and failed fences. Paired renderer/QEMU source checks
  preserve ownership through a failed poll and reject the old host ABI.
  The [full renderer recipe](probes/utm-virgl-host/host/README.md) builds and
  links with current libepoxy 1.5.10 on macOS. Direct Apple M3 acceptance
  passes texture readback, decoded framebuffer clears, shader triangle pixels,
  real fences and three
  cleanup/reinit cycles; a
  reproduced null-context cleanup failure is fixed. Truncated command payloads
  also return EINVAL instead of false success, verified through the full native
  decoder with valid-command controls. Reported surface/GL errors also reject
  classic submissions and poisoned contexts, with native checks both with and
  without upstream GL error checking. [Query results](probes/utm-virgl-host/host/query-results.md)
  reject incomplete backing and preserve delayed errors/fence ownership;
  native Metal and causal sanitizer contracts pass. A separate
  [native reset test](probes/utm-virgl-host/host/native-reset.md) passes three
  live-resource resets, cancelled-fence checks and shader rendering after
  ID reuse. This does not establish interruption of running GPU work or a
  guest 3D reset. The [full paired QEMU
  recipe](probes/utm-virgl-host/qemu/README.md) also builds and passes an isolated
  2D guest boot on ANGLE Metal, including libdrm and 32 GEM/PRIME lifetimes.
  Three [real QMP resets](probes/utm-virgl-host/qemu/reset.md) with a live guest
  2D GEM resource also pass, including four Metal renderer initializations.
  The [Cocoa context repair](probes/utm-virgl-host/qemu/cocoa-context.md) additionally
  enables the installed guest's four-frame VirGL DRM check on Metal. In-flight
  3D reset/display lifetimes and a complete accelerated session remain
  unverified. The host profile defaults to OFF; only the separate VirGL trial
  kernel explicitly requests guest VirGL.
- [Native Phosh session](probes/phosh/README.md): Phosh 0.58.0 builds and
  runs inside GNOME/X11 through Phoc and software-rendered Wayland.
  Stevia screen-keyboard input in English/Russian, a saved text document
  and the patched GTK4 Demo were verified.
- [Current Plasma Mobile](probes/plasma-mobile/README.md): Plasma Mobile
  6.7.5 builds and installs on the AArch64 VM; KWin displays a real Qt Wayland
  window with keyboard input. Activities activation and the upstream
  application menu are checked. The complete mobile workflow still needs
  the common OpenGL stack and an enabled KWin shortcut backend.
  The [Qt private mutex event](probes/plasma-mobile/toolkit/tests/qt-mutex/README.md)
  has source-level descriptor-pressure, sanitizer and target ABI checks;
  updated package and physical runtime acceptance remain pending.
  [Qt 6.12/KF6.33 source recipes](probes/plasma-mobile/toolkit/README.md)
  and the [shared FFmpeg9 recipe](profiles/common-media/README.md) pass
  source/export checks. Qtbase, SVG, ShaderTools, ImageFormats, LanguageServer and Declarative 6.12.0 now pass
  [Mac cross packaging and sysroot installation](probes/plasma-mobile/toolkit/cross/qt-packages.md).
  [Installed CM5 Core/Gui/SVG checks](probes/plasma-mobile/toolkit/tests/qt-consumer/README.md)
  pass thread signals, resources, image pixels, plugin errors and SVG replacement.
  [Qt Wayland/EGL on CM5](probes/plasma-mobile/toolkit/tests/qt-wayland-gl/README.md)
  passes V3D shader pixels, repeated processes and rejection checks with labwc.
  [Qt Quick on V3D](probes/plasma-mobile/toolkit/tests/qt-quick-gpu/README.md) also
  passes compiled QML scene/layer pixels and process restart. The complete
  Plasma migration remains pending. [Frameworks cross packages](probes/plasma-mobile/toolkit/cross/frameworks.md)
  now include six current Frameworks libraries. CM5 checks cover generated
  configuration persistence, native file events and locale lookup; shared-cache
  operation and the complete Plasma session remain pending. Native
  audio API/registration and host metadata extraction checks pass.

- [Openbox](probes/openbox/README.md) and
  [Enlightenment](probes/enlightenment/README.md): Openbox 3.6.1 and
  Enlightenment 0.27.1/EFL 1.28.1 pass native software X11 window management,
  keyboard input through XTEST, text editing/saving and session exit.
  The [shared launcher and runtime test](probes/x11-desktops/README.md)
  retain the user's HOME and isolate session configuration and processes.
- [awesomeWM](probes/awesome/README.md): the 4.3 source probe uses LGI 0.9.2
  with the common system Lua. Native build, LGI/icon regressions and the
  same X11 window/input/save/exit workflow pass. Patches correct startup
  pthread linkage, Lua 5.4 version reporting and the WM selection name.
- [Xfce](probes/xfce/README.md): pinned 4.20 components, libwnck 43.3 and
  Mousepad 0.7.0 build and run in an isolated NetBSD 11/AArch64 UTM session.
  [Native checks](probes/xfce/VALIDATION.md) cover Thunar navigation,
  Mousepad save/reopen/edit, menu application launch, X11 window/input
  behavior and clean exit. Hardware input and GPU acceleration are unverified.
- [Kodi source probe](probes/kodi/README.md): the latest stable Kodi 21.3
  consumer uses current PCRE2 10.49 with focused capture, ownership and failure
  regressions. Native ASan/UBSan, Cppcheck baseline comparison, Clang Static
  Analyzer and GCC16 AArch64 cross-link checks cover the source changes. Kodi
  has no NetBSD backend yet; packaging, installation and playback remain pending.
- [Installer XFCE profile](profiles/installer-desktop/README.md): pinned
  pkgsrc amd64 binaries and an original dhcpcd-ui 0.8.0 leaf adapted to GTK3.
  Source hashes, cross build, native package creation and installer contracts
  are checked. Complete amd64 UEFI USB installation, cold boot, XFCE/Thunar and
  visible network preferences pass in the paired OS candidate. Physical radios remain unverified.

The graphical entries remain experimental probes,
not installable packages or phone images. Each recipe records its tested
runtime and platform boundaries.
Helpers stop on errors and keep output in private user directories.

## Package integration

The preferred foundation for package recipes is
[pkgsrc](https://www.netbsd.org/docs/pkgsrc/components.html), already used
by EmberBSD's NetBSD-derived package environment. It provides upstream
fetching, checksums, patches, dependency handling and binary packaging.
This repository does not implement another package manager.

`upstream/pkgsrc` pins the pkgsrc-2026Q3 base as a Git submodule. Local recipes
under `pkgsrc/` use ordinary `Makefile`, `distinfo`, `DESCR`, and `PLIST` files.
`scripts/pkgsrc-export-stage.py` exports that pinned base and adds the local
recipes to a stage that every task of one Ports state shares (see below). A local recipe can replace an upstream
recipe only if `pkgsrc/replaces` names its path, one path on each line.
`pkgsrc/defaults.mk.conf` holds package defaults for every build. The export
copies it to `EMBERBSD-DEFAULTS-MK.CONF`; the common tools `mk.conf` files
and the Darwin bootstrap profile include it.
The make environment runs with `LC_ALL=C`; the defaults give archive
extraction alone `LC_ALL=C.UTF-8`, so bsdtar can write UTF-8 member names.
`profiles/common-build-tools/tests/extract-locale.py EXPORTED_PKGSRC MAKECONF`
runs the real recipe extract command on such an archive.

The export keeps one version of each versioned package family, as EmberBSD
does for LLVM. `pkgsrc/versions.mk` lists each family as `FAMILY=KEPT`
PKGPATH patterns. Local patches make the kept version the only default and
accepted value of each version knob (`pyversion.mk`, `luaversion.mk`,
`phpversion.mk`, `nodeversion.mk`, `rubyversion.mk`, `pgsql.buildlink3.mk`
and `mysql.buildlink3.mk`), so each default has one source. The export
removes the other versions and their category `SUBDIR` lines, and fails if the
kept version is missing or a local recipe adds an old one. The defaults file
includes the same list as `EMBERBSD-VERSIONS.MK` and sets `PKG_FAIL_REASON`
for any other version. Patch a consumer onto the kept version instead of
adding an old one. `profiles/common-build-tools/tests/version-families.sh`
checks an export and the guard. `profiles/common-build-tools/tests/one-version.py`
checks a whole export: version families, version knobs and recipe pins, default
selections that name a removed or older version, dangling package references,
duplicate local copies and shared libraries installed by two packages. Its only
version exception is the per-platform GCC 16 override. `--check` selects parts.

`pkgsrc/export.conf` lists the other export inputs, one on each line, with
tabs between the fields. The export uses them in the order of the file:

- `recipe SOURCE PKGPATH` copies a complete recipe from a profile.
- `patch FILE` applies an infrastructure patch with zero fuzz and disables
  patch backups (`-F 0 -V none`). The SDK worker sets `PATCH_VERSION_CONTROL=none`.
  Use the documented patch options to preserve file-name selection and `/dev/null` additions; `--posix` is incompatible with that behavior.
- `git-apply FILE MANIFEST` applies a binary patch after it checks the
  SHA256 in `MANIFEST`.
- `recipe-patch FILE PKGPATH NAME` adds a patch to a recipe and its
  `distinfo`.
- `file SOURCE DEST` copies a configuration file or helper into the export.

Source preparation needs Python, Git and patch. It does not compile code
or require an existing SDK or host GCC16 installation. It reads only the
pinned pkgsrc commit, so `--depth 1` skips the pkgsrc history. A `shallow`
setting in `.gitmodules` or `clone --shallow-submodules` would still fetch
the history below a pin that is not the upstream branch tip
(`scripts/tests/test_pkgsrc_submodule_depth.py`):

```sh
git submodule update --init --depth 1 upstream/pkgsrc
python3 -B scripts/pkgsrc-export-stage.py prepare /absolute/stages \
    --sdk-source /absolute/EmberBSD-SDK --git /absolute/git --patch /absolute/patch
```

Use explicit executable paths for Git and patch. The installed control Python
is sufficient for this source-data operation. The compiler and package
builds then use the native Ports prefix, commonly named `host-pkg-llvm`.
Its packages use native Ports Clang/LLVM by default. GCC remains an explicit
platform choice. The cross SDK consumes that same prefix.
See [native tool selection](profiles/common-build-tools/cross/native-toolset.md).

The stage runs the exporter `scripts/prepare-pkgsrc.py`, which selects only
Git and patch through the shared SDK loader. It requires no compiler, producer
receipt or prefix Python.
Python uses its standard library for archives, hashes and copies.
The subprocess PATH contains only the selected source-tool directories.

Source preparers accepting `--pkgsrc-export` also accept `--export-patch`
for the patch executable that produced that existing export. It defaults to
`--patch`; the latter remains the tool used to apply new source patches.

A stage is never updated in place: a changed input has a new fingerprint, so
`prepare` publishes a new stage next to the old one and consumers select it.

The SDK `scripts/pkgsrc-export-stage.py prepare ROOT --sdk-source SDK --git GIT --patch PATCH`
publishes one stage at `ROOT/FINGERPRINT`. Source owners accept that stage via
their `--pkgsrc-export` option; the same stage can serve source preparation and
the OS release builder's gettext input, avoiding a second full pkgsrc export.
A stage carries a version 5 `pkgsrc-export.json` receipt;
older receipt formats and `pkgsrc-stage.json` are not accepted. The stage key
includes this receipt format, so a new stage does not collide with a retired one.
Update the SDK and Ports together; the stage CLI requires explicit `--sdk-source`.

A task that only reads pkgsrc (a build, an order, a check of one recipe)
takes its tree from such a stage and never exports its own copy: each export is
a full tree of about 0.8 GiB, and tasks that exported their own copies filled
build disks with identical trees. Use one `ROOT` per host for all tasks, for example the SDK workspace's
`stages/pkgsrc-export`; every task of one Ports state then reads the same
`ROOT/FINGERPRINT/pkgsrc`. Runs that prepare the same fingerprint at once take
`ROOT/.lock-FINGERPRINT` in turn, so only one of them exports
(`profiles/common-build-tools/tests/pkgsrc-export-stage.py NEW_WORK GIT
PATCH` checks this). A stage is never updated in place; a task that needs to
change recipes commits them and prepares the new fingerprint.

A reader holds the shared lock `ROOT/.lock-FINGERPRINT` while it uses a stage.
Python readers take it before verifying the stage. For a staged `PKGSRCDIR`,
`cross-bulk.sh` selects the host Python and SDK source in one bmake query.
With the shared lock held, the controller checks the receipt, verifies the
native tools and runs the package operation. Dependency workers inherit the
selected Python, verified native selection and lock descriptor. Each worker
checks the lock helper before it queries package metadata.
If prune removed the selected stage before the lock was acquired, run
`prepare` again and use the directory it returns.

To replace one stage, switch its consumers to the new stage first.
Check saved configurations too. An idle profile holds no reader lock.
For the first `cross-bulk.sh build` or `selected-build` with the new stage,
set `CROSS_BULK_RETIRE_STAGE` to the absolute path of the previous stage.
The controller retires that stage only after the build succeeds.
It keeps all other stages. A busy stage stays in place.
To retry after the last reader exits, run
`scripts/pkgsrc-export-stage.py retire CURRENT PREVIOUS`.
Both arguments name fingerprint directories under the same root.
The command checks both receipts and the pinned revisions under lock.
It refuses an ordinary source directory. It also refuses an old tree
with a file or directory changed after the receipt was written.
Check for local changes before retirement. Timestamps alone cannot prove
that a tree is unchanged.
Its JSON report lists removed and busy stages. A retry after removal succeeds.
If a removal stops after the rename, the next attempt identifies the
remaining `.prune-KEY-PID` directory and stops. Confirm that the remover
has stopped and inspect that directory for files to keep. Remove only
that verified remainder, then retry `retire`.

`scripts/pkgsrc-export-stage.py prune ROOT --sdk-source SDK --git GIT --patch PATCH`
removes every stage except the current fingerprint, and the partial exports of
ended processes, but only a stage whose lock it can take exclusively at once.
A stage in use stays until a later prune. It prints the removed and busy
stages and the bytes freed.

Prepared-source identities retain only the current effective recipe and owner
digest. Receipts carrying `legacy_api2_sha256` are retired too. For a one-time
transition, stop consumers and have the current source owner prepare and verify
a sibling tree. Validate the existing tree with the SDK payload verifier and
compare its complete tree digest with the newly prepared tree. When both digests
and package identities match, atomically replace only the old receipt with the
new owner-generated record; preserve payload files, their timestamps and build
objects. Verify the rebound tree with the current owner before resuming users.
Do not merely delete legacy fields or accept a mismatched payload. If the source
really changed, use the owner's normal source refresh and preserve unchanged
files. Remove the retired derived stage only after its replacement is accepted;
no runtime reader or adapter for retired formats is provided.

The callable remains
`export_pkgsrc(root, destination, selection=selection, runner=runner, scratch=scratch)`.
The runner takes argv and optional `cwd` and bytes `input`. It returns
captured bytes and preserves child failures. The callable returns the pkgsrc
revision. The CLI removes its scratch archive after child completion.
Callers that use the SDK process runner retain scratch on `ProcessOwnershipError`.

For isolated source-data tests, set `EXPORT_TEST_GIT` and `EXPORT_TEST_PATCH`
to explicit host tools. `scripts/tests/export-composition.sh` exercises the
same exporter with these test inputs. It does not build any packages.

The destination must be new. The export takes no profile argument. Before it
creates the destination, it checks each recipe: the `Makefile` exists, each
patch matches its `distinfo` checksum, there are no undeclared patches, and
each link stays in the repository. A path that upstream already has must be in
`pkgsrc/replaces`, and each `pkgsrc/replaces` path must exist in both trees.
Builds must work on case-insensitive file systems, such as the default macOS
file system. Put `WRKOBJDIR` on any local file system. A package that fails
only on a case-insensitive file system has a defect in its recipe.
`sh scripts/tests/prepare-pkgsrc.sh` tests the finite fixture checks of the exporter.
Set `EMBERBSD_SDK_SOURCE` to the explicit SDK API1 source for the typed
`ProcessOwnershipError` control. `"$PY" -B scripts/tests/test_prepare_pkgsrc.py`
tests real Git binary patches,
zero fuzz, empty-file removal, archive links, modes, statuses, direct CLI selection,
and caller-owned scratch retention. The ownership error is injected; no real
unproven child runs in that control.
`sh scripts/tests/export-composition.sh NEW_WORK` exports the real tree and
compares each recipe with its source.
`BMAKE=/absolute/host/bin/bmake sh scripts/tests/bootstrap-inputs.sh
/absolute/new-pkgsrc` checks that the export keeps each input of the pkgsrc
bootstrap: the copied `files/` source trees and the bootstrap packages, with
`BOOTSTRAP_PKG` set and no distfiles.

Before a bulk build, check that the export satisfies its own dependencies:

```sh
python3 scripts/check-export-depends.py --pkgsrc /absolute/new-pkgsrc \
    --makeconf /absolute/private-mk.conf --bmake /absolute/host/bin/bmake \
    --pkg-admin /absolute/host/sbin/pkg_admin --work /absolute/new-check
```

The check reads the `DEPENDS`, `BUILD_DEPENDS`, `TEST_DEPENDS`, `TOOL_DEPENDS`
and `BOOTSTRAP_DEPENDS` entries of each package, including the buildlink API
patterns. Each pattern must match the `PKGNAME` of its provider in the export.
The check uses an empty package database, so installed packages cannot hide a
gap. It follows the pkgsrc rules for host tools: a cross package passes its
target settings to the native tool build, and a multi-version provider gets
the requested pattern in `PKGNAME_REQD`. Like a pkgsrc dependency build,
each query reuses the build-host facts (`OSX_*` and `NATIVE_*`) from
`MAKEFLAGS`, so the host probes run once. It checks every package by default;
`--root PKGPATH` checks one package and its dependency closure. It writes
`findings.tsv` and `rejected.tsv` (packages with `PKG_FAIL_REASON` or
`PKG_SKIP_REASON`) into the new work directory. An unsatisfied pattern, a
missing provider or a failed query makes it exit 1.
`python3 scripts/tests/test_check_export_depends.py` tests it on a fixture.

### Package revisions

Some packages set `PKGREVISION` only for the cross build or only for the
native build, and some `buildlink3.mk` pins name such a revision. A pin that
the build cannot satisfy makes the pkgsrc depends step rebuild the provider
inside the consumer's build. `python3 scripts/check-cross-revisions.py
pkgsrc` checks these pins without bmake: an exact pin on a package with a
conditional revision is an error, and a `>=` pin may not name a higher
revision than the cross or native build that it applies to sets for the same
version. It also checks an export when given its path. With `--base REV` (the commit
before the change, for example `origin/main`) it also rejects a bookkeeping
revision bump, see below.
`python3 scripts/tests/test_check_cross_revisions.py` tests it.

A package revision (`PKGREVISION`, the `nbN` of the package name) is a new
package: the full package name is part of the reuse key. Change it only when
the installed files of that package change for the role and architecture that
are built: a patch or recipe change in the compiled source, new options, flags
or configure arguments, a changed `PLIST`, install script or file, or a
provider whose SONAME or install name changed
(`scripts/compare-built-providers.py` reports `consumer_revision_bump`). In
the last case raise `BUILDLINK_ABI_DEPENDS` of the provider in its
`buildlink3.mk` in the same change. When the change applies to one role
(native or cross) or one architecture, change only the revision of that build
with a conditional revision (see above). Do not change a revision for:

- a test, documentation, comment or license-text change that is not installed;
- the same number on all targets ("alignment") or a preserved number;
- a dependency pattern change that the installed providers already satisfy;
  a build that retired its work directory has no objects to repackage, so
  `cross-bulk.sh` compiles the package again. A new runtime dependency that
  the package needs is a package change;
- a provider update that keeps every SONAME: the reuse key rebuilds exactly
  the consumers whose providers' ABI changed, under their names;
- a failed build, upload or cleanup.

`check-cross-revisions.py --base REV` rejects a raised or added
`PKGREVISION` when, since REV, nothing else changed in the directory of the
file that sets it (comments, blank lines, `*.md`, `README` files and `tests/`
do not count) and no `buildlink3.mk` that the package includes, directly or
through other `buildlink3.mk` files, raised `BUILDLINK_ABI_DEPENDS`.
The check compares numeric lower bounds in pkgsrc version order, including
the `nb` revision. It can compare the same package prefix, such as
`${PYPKGPREFIX}`, across both versions of the file. It follows literal
includes of recipe files, such as `Makefile.version`, to resolve package
versions. A version computed only during a build supplies no static ABI
evidence. Run the check before each push that changes a revision.

`cross-bulk.sh` reuses a package by its key: the recipe digest (evaluated
build variables, the recipe's own files and the statements of shared
makefiles), the ABI of its providers and the target ABI. A comment in a
shared makefile rebuilds nothing; a library provider that was rebuilt or
updated without an ABI change (SONAME, exported symbols, header, pkg-config,
libtool and CMake statements; its own version does not count) rebuilds no
consumer. A new version or revision of a provider that runs on the build host
(a build tool such as `moc`) rebuilds its consumers.
The digest includes evaluated `OPSYS` and `OS_VERSION` values. Native nodes
use the host OS values; cross nodes use the selected target OS values. It also
includes selected host tool identities, including host LLVM. Changes to these
inputs rebuild the affected package objects.
When an external change that the key does not see requires new objects,
change the recipe. Use `>=` dependency patterns where the ABI permits: the
dependency patterns are part of the key. See
[the reuse key](profiles/common-build-tools/cross/docs/reuse-key.md#reuse-key).

Preserve signed archives for publication recovery instead of rebuilding
or resigning them under an immutable name. Check the evaluated selected graph
before compiling, including exact runtime/SDK dependencies and native tool roles.

QtBase's cross runtime/devel revisions are declared once in
[`package-revisions.mk`](pkgsrc/x11/qt6-qtbase/package-revisions.mk).
Its exact devel-to-runtime dependency and revision refusal checks derive from
those declarations. Keep the separate native revision and API/ABI floors
independent. When changing the runtime revision, check whether the resulting
devel dependency metadata needs its own revision before publication. Complete the package update while preserving that exact dependency.
The [bmake metadata regression](pkgsrc/x11/qt6-qtbase/tests/package-revisions.py)
checks both target architectures, invalid overrides and a simulated single
revision edit; it does not compile Qt or qualify package installation.

### Probes and toolkit recipes

Experimental probes remain under `probes/`
until their package integration and runtime are validated. No signed binary
package repository is provided yet.

The export uses the pinned upstream gmake and dtc recipes. The
[board-firmware toolchain](probes/firmware-toolchain/README.md) is an
incomplete probe and is not exported.

The Qt, Frameworks and Plasma toolkit recipes are canonical recipes in `pkgsrc/`.
The [toolkit source checks](probes/plasma-mobile/toolkit/tests/manifest.md) cover
the 160 selected recipes, shared source owners, supplemental archives and patch publication.
This verifies reproducible source inputs, not a complete desktop session.

## Contributions and provenance

All repository material is written in English. Record the upstream
version, URL, archive hashes, license and origin of each patch. Preserve
upstream copyright and SPDX notices. State whether patches are local,
submitted upstream or accepted upstream; AI assistance is not concealed.

Distinguish a configured project, a compiled library, passing tests and
a working application. Keep logs and downloaded artifacts outside Git.
Examples that use these ports belong in
[EmberBSD Examples](https://github.com/oxtech-ember/EmberBSD-Examples).

## Related EmberBSD projects

[EmberBSD](https://github.com/oxtech-ember/EmberBSD#emberbsd-ecosystem) is the
central project and the entry point for the ecosystem.

- [EmberBSD](https://github.com/oxtech-ember/EmberBSD) — OS, drivers, boards and system builds.
- [EmberBSD-Examples](https://github.com/oxtech-ember/EmberBSD-Examples) — standalone demonstrations using these dependencies.
- [EmberBSD-Runtime](https://github.com/oxtech-ember/EmberBSD-Runtime) — application execution and device operations; design stage.
- [EmberBSD-SDK](https://github.com/oxtech-ember/EmberBSD-SDK) — application contracts and development tools; design stage.
- [Ember-Agent-Skills](https://github.com/oxtech-ember/Ember-Agent-Skills) — instructions for AI coding assistants, ports and tested contributions.

## Connect developer skills

[Ember-Agent-Skills](https://github.com/oxtech-ember/Ember-Agent-Skills#use-in-your-development-environment)
provides portable Agent Skills packaged with Agent Plugins. Use the installation
method supported by your development environment. Codex is one verified host.

Use a Codex CLI with plugin support:

```sh
codex plugin marketplace add oxtech-ember/Ember-Agent-Skills --ref main
codex plugin add emberbsd-development@ember-agent-skills
```

Start a new conversation and ask `$emberbsd-repository-guide` to prepare a
port, run the appropriate checks and open a tested contribution. Follow the
[installation, verification and update guide](https://github.com/oxtech-ember/Ember-Agent-Skills#use-in-your-development-environment)
for the complete procedure and other assistant environments.
