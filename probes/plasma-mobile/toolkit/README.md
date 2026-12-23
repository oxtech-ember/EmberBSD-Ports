# Common Qt and Frameworks source candidate

This layer prepares **Qt 6.12.1 LTS** and **KDE Frameworks 6.33.0** for the
common GCC 16 / LLVM 23 userspace migration. It extends the existing
[common build-tools profile](../../../profiles/common-build-tools/README.md).
It does not install another Qt prefix for Plasma. Final package paths remain
`/usr/pkg` and `/usr/pkg/qt6` inside the common staging environment.

**Qtbase, SVG, ShaderTools, ImageFormats, LanguageServer and Declarative 6.12.0 cross packages pass normal package
checks and installation into the build sysroot.** Their [package receipt](cross/qt-packages.md)
also links the accepted CM5 Core/Gui/SVG runtime consumer. These receipts predate the
6.12.1 source update; package rebuild and target acceptance remain pending.
The [Wayland/EGL consumer](tests/qt-wayland-gl/README.md) also passes on V3D
with an isolated labwc output. The [Qt Quick consumer](tests/qt-quick-gpu/README.md)
also passes compiled QML scene/layer pixels on V3D. Each linked receipt defines its package and runtime
scope. Complete Plasma Desktop and HDMI acceptance remain pending.
See the [migration sequence](MIGRATION.md) and the
[actual Mobile graphics contract](../kwin/MOBILE-GRAPHICS-CONTRACT.md).

The Qtbase 6.12.0nb1 [private mutex event](tests/qt-mutex/README.md) avoids
file-descriptor allocation by its NetBSD mutex pool. Actual-source sanitizer,
target compilation and public ABI checks pass. A fresh complete QtBase package
also passes normal package checks and the archive audit. The same retained
public consumer passes on CM5: 145 contended mutexes keep the descriptor count
at three, instead of exhausting the old library's 1024-descriptor limit.
The complete desktop session remains outside this acceptance.

The NetBSD [KDirWatch descriptor budget](tests/kdirwatch-budget/README.md)
uses the existing Stat backend when unique Qt paths reach half the finite soft
descriptor limit. Actual-source baseline, boundary, failure and sanitizer tests
pass. The accepted nb3 package also passes the installed directory-tree and
descriptor-count regression on CM5. The nb4 [entry lifecycle contract](tests/kdirwatch-entries/README.md)
checks recursive child creation, parent removal, and repeated missing-file events
against the complete native library. Its target-package acceptance remains pending.

## Prepare the source tree

The toolkit recipes are canonical recipes in `pkgsrc/`. `pkgsrc/replaces`
lists the recipes that replace upstream recipes. `pkgsrc/export.conf` exports
[pkgsrc/plasma-toolkit.mk.conf](../../../pkgsrc/plasma-toolkit.mk.conf) and the
source manifests of this directory. `sources.tsv` and `source-owners.tsv` select the toolkit
recipes and pin their archives. The normal export includes the toolkit:

```sh
git submodule update --init --depth 1 upstream/pkgsrc
# Provide a verified source-data export at /absolute/new-pkgsrc. See the root README.
sh probes/plasma-mobile/toolkit/validate.sh probes/plasma-mobile/toolkit
```

The common graphics profile supplies iso-codes, Hunspell and the US English
dictionary. The toolkit supplies the libinotify cross adaptation
and [tested litehtml 0.10nb1 / gumbo 0.14.1 packages](cross/html.md) for QtTools.

[attr 2.6.0](tests/attr/README.md) also passes normal cross packaging, ELF ABI,
public-header and manual-alias checks. Its private CLI backend uses native
EmberBSD xattrs; filesystem and installed-consumer acceptance remain separate.

The toolkit includes 22 Qt modules and all 68 Frameworks recipes present
in the pinned pkgsrc, plus Extra CMake Modules. Their original recipes come
from pkgsrc `fff4deb639a1a640476203c80f752fb77b6cb14b`. The shared version files
reject older command-line versions and unprepared Qt/Frameworks recipe paths.
Buildlink requirements select the new versions, including transitive consumers.
Qt's common build and consumer files require GCC 16.2.

The [optional QtQuick3D importer](tests/qtquick3d-importer.md) retains Assimp
by default. An explicit `-assimp` package omits model import while keeping
the core modules. Its native amd64 package checks pass; scene, model-loader
and spatial-audio runtime acceptance remain separate.

Qt Multimedia keeps its core SpatialAudio API and normal audio/video support.
Its `quick3d-spatialaudio` package option is off by default; enable it when the
QML SpatialAudio integration with QtQuick3D is needed. This avoids pulling the
Quick3D renderer/tool chain into the ordinary multimedia closure.

[Qt TextToSpeech](tests/qt-speech/README.md) and [KCMUtils](cross/kcmutils.md)
now have complete cross packages and bounded CM5 acceptance.
[libplasma and PlasmaActivities](cross/libplasma.md) also have complete packages;
native KPackage tooling and the non-GLVND EGL provider are checked separately.
[Current Noto fonts](cross/fonts.md) pass installed-data and indexing checks.
[The full KWin dependency migration](cross/desktop-session.md) retains the screen
locker and KCMs. ConsoleKit's real session launcher passes CM5 regressions;
complete desktop, ordinary-user login and device ownership remain pending.
[KWin 6.8 on CM5](cross/cm5-kwin.md) selects OpenGL ES/V3D on a virtual output.
All Plasma recipes use the release in [plasma6.mk](../../../pkgsrc/meta-pkgs/kde/plasma6.mk).
A new recipe inherits this release when it includes the file.
Update the source checksums and the toolkit manifest with each release.
Data-only recipes set `PLASMA6_DATA_ONLY=yes` before the include to omit the build tools.
The shell selects desktop OpenGL/V3D. Its current pixel test fails after GPU buffer allocation errors.
The earlier KWin 6.7.5 acceptance covered two Qt Quick client pixel lifecycles.
HDMI presentation and the complete Plasma session remain unaccepted.

The [prepared-package workflow](cross/desktop-package-set.md) audits the actual
archive checksums, runtime closure and compiled checks. The current 333-package set passes those gates.
The isolated Desktop test rejects an empty or transparent capture.
The complete classic-session runner still requires target execution.

Cross-build on the development host using the [cross workflow](cross/README.md).
The shared `meta-pkgs/kde/Makefile.common` defaults test targets off across
Frameworks, Plasma and Gear recipes; set `KF6_BUILD_TESTING=ON` to include them.
The board installs the resulting packages and runs acceptance tests.
For an alternative native build, a private MAKECONF includes the exported
`EMBERBSD-COMMON-TOOLS-MK.CONF`, then
`EMBERBSD-COMMON-GRAPHICS-MK.CONF`,
`EMBERBSD-COMMON-MEDIA-MK.CONF` and finally
`EMBERBSD-PLASMA-TOOLKIT-MK.CONF`. The latter selects GCC 16.2 and release
compiler flags without changing `/etc/mk.conf`. Native builds default to one
worker and retain an explicit `MAKE_JOBS` resource limit from the caller.
The migrated Qt Multimedia/KFileMetadata recipes use the
[common FFmpeg9 profile](../../../profiles/common-media/README.md).
The toolkit requires the [common graphics source profile](../../../profiles/common-graphics/README.md)
with Mesa26.2.4nb4/libdrm2.4.134nb2 and disables native GL/GLU/DRM providers.
Qtbase selects its EGL-device PLIST from the canonical package header;
Qtbase configuration and target check-files pass. Runtime plugin discovery remains a gate.
Cross builds use the [cross workflow](cross/README.md). Native tools retain
their host compiler; the cross caller selects parallelism. Package and consumer
acceptance remains separate from source checks.

## Current desktop providers

The toolkit rejects GTK2, SDL 1 and SDL2 recipes. Port each consumer before
adding it to this profile. The policy regression uses the production file:

```sh
BMAKE=/absolute/bmake sh tests/modern-providers.sh mk.conf /absolute/new-results
```

SDL3 3.4.18 now passes full cross packaging and installed CM5 checks.
The migrated Plasma game-controller source passes eight CM5 cases, also with UBSan.
[Provider acceptance and limits](cross/desktop-providers.md) distinguish this
component result from the complete Desktop. Cross builds use the native Wayland scanner.
D-Bus, common Mesa OpenGL, DRM, Wayland and X11 are selected by default.
SDL's IBus backend remains an explicit option. PipeWire, sndio, libudev and
io_uring retain the inherited recipe limits; those backends are not accepted here.

Plasma selects Fcitx5/Qt6 and core libcanberra without mandatory GTK.
The current Fcitx source candidates retain Wayland and the KF6 configuration UI.
Their target packages and the complete desktop closure still require acceptance.
A policy check alone does not establish that every transitive provider is current.

## Provenance and patch decisions

Original pkgsrc RCS identifiers, recipe ownership, upstream licences and
patch explanations are retained. The manifest and adaptations are
AI-assisted EmberBSD work; these changes have not been submitted or accepted
upstream. [sources.tsv](sources.tsv) records original archive URLs and SHA256.
The shared CSS parser uses the [common Cargo source and notices contract](../../../pkgsrc/devel/cxx-rust-cssparser/README.md#common-cargo-source-and-notices).
Qt hashes were compared with the official `.sha256` responses. Frameworks 6.33 archive
hashes are checked against the release server's `.sha256` files; this is not a claim
of release-signature verification. The recipes also record BLAKE2s, SHA512,
size and pkgsrc's RCS-filtered patch SHA1.

| Imported patch | Decision for the current toolkit |
| --- | --- |
| QDoc supported-Clang list | Drop: Qt 6.12 already names Clang 23.1 and 22.1. |
| QDoc QualTypeNames include workaround | Drop: Qt's vendored implementation now contains the LLVM 22+ API adaptation and its QDoc-specific behavior. |
| Qt icon theme fallback | Drop: upstream change 763319 is present in the archive. |
| Eight KCodecs `std::format` replacements | Drop: these only compensated for GCC 12. The current profile requires GCC 16 and retains upstream C++20. Native KCodecs checks are still required. |
| Qt file-transfer portal | Require a successful target `O_PATH` compile check. Plain Wayland URI transfer remains available when path-only descriptors are absent; read-only opens are not an equivalent substitute for the portal descriptor contract. |
| Qt syncqt build ordering | Refresh context around the additional generated documentation headers; preserve the pkgsrc dependency. |
| Qt archive-API configure switch | Refresh context; preserve the pkgsrc libarchive workaround. |
| Qt NetBSD thread naming | Refresh context around the VxWorks addition; preserve the NetBSD signature. |
| Qt Quick Test Solaris linker option | Refresh context around the Android target block. |
| Qt audio temporary buffer | Refresh context around the upstream nonblocking annotation; retain the NetBSD alloca branch. |
| Qt FFmpeg VAAPI linkage | Link VAAPI directly on platforms where the Linux/Android stub helpers are unavailable, even when FFmpeg metadata lists `va`. Preserve Linux/Android stub selection. |

Qt uses the [common CUPS printing provider](../../../profiles/common-graphics/README.md).
It shares the release, target GSSAPI selection and cross checks with other consumers.

The [network prerequisites](cross/network-dependencies.md) now include current
libidn2/GSettings releases and native cross-build generators for libproxy.
The [security prerequisites](cross/security-dependencies.md) and
[KArchive package](cross/archive.md) also have cross-build corrections and
bounded CM5 consumer checks.
[Current libsecret 0.21.8.2](cross/libsecret.md) retains introspection, Vala and
reference documentation. Its native peer-credential regression passes on CM5.
[QCA 2.3.12](cross/qca.md) now includes its OpenSSL provider, target trust store
and relocatable CMake exports. All 25 selected upstream invocations complete
on CM5 after relocating one test-data directory; optional unsupported algorithms
remain untested. Installed KWallet passes 19 upstream rows and independent
D-Bus activation for both compatibility names on CM5.
[KIO and the shortcut service](cross/desktop-frameworks.md) also have full
cross packages and focused installed CM5 tests; the complete desktop is pending.
Their focused source checks, curl metadata regression and CM5 API tests pass;
complete installed desktop acceptance remains pending.

[Native KDocTools](cross/doctools.md) generators come from the native Ports
package `devel/kf6-kdoctools-generators`; a cross bulk needs no host setting.
The full target package and DocBook recipe checks pass; target execution
remains pending.

[The earlier Plasma 6.8.0 prerequisites](cross/plasma-prerequisites.md) included complete
KWayland, KDecoration, layer-shell-qt and KNightTime cross packages. The installed
KWayland mouse-button wire regression passes on CM5. KWin selects V3D;
the complete Plasma session is not yet accepted.

[The earlier Plasma volume controls check](cross/plasma-volume.md) used Plasma PA 6.8.0 and
PulseAudioQt 1.9.0. The Workspace recipe declares its notifications QML provider.
Seven installed component tests and a real QML import pass on CM5.
Actual sound output and full-session integration remain separate requirements.
[KDE runtime source contracts](tests/runtime-source-contracts/README.md) cover
helper argument lifetime, D-Bus errors, failed file-watcher registration, and
KDED target helper paths in cross builds.
Workspace nb3 and KCoreAddons nb2 pass four helper and 38 filesystem-event cases on CM5.
[Workspace configuration checks](tests/workspace-config.md) verify menu installation
and preserve local edits during removal and reinstallation.

[Designer plugin recipes](cross/designer-plugins.md) retain the full target payload.
[Breeze generator repairs](cross/breeze.md) preserve input SVG files and reject
XML conversion failures, with native regression and sanitizer checks.

The [Frameworks cross workflow](cross/frameworks.md) records accepted KI18n,
KCoreAddons, KConfig, KCodecs, KGuiAddons and KWindowSystem package builds.
CM5 checks cover configuration persistence, native file events and locale lookup.
Shared-cache operation, remaining Frameworks runtimes and Plasma remain pending.

The remaining pkgsrc patches apply to the verified sources with zero fuzz.
The recipes select 72 Frameworks 6.33.0 archives, including Extra CMake Modules. The earlier 6.32.0 build packaged KArchive for AArch64.
Retaining a portability patch does not establish runtime support for every
platform mentioned by it. No upstream source archive or binary is stored here.

[Current spelling dependencies](cross/spelling.md) now cross-package Aspell,
Hunspell and full Sonnet. CM5 checks cover the Aspell suffix regression, upstream
text/Unicode cases, 172 Hunspell cases and matching native/target language models.
KWin and a complete accelerated Plasma session remain unfinished.

## Reproduce the source checks

Download the original archives listed in sources.tsv to a private directory.
The checks require BSD make, CMake, tar, patch, shasum, OpenSSL with
BLAKE2s support, and selected host Python. Set `BMAKE`, `CMAKE`, `OPENSSL` and
`HOST_PYTHON` when necessary.

```sh
sh probes/plasma-mobile/toolkit/tests/source-profile.sh \
    /absolute/verified-distfiles /absolute/new-source-check
```

The check covers all recorded archives, patch hashes and forward applications,
corrupted archive rejection, repeated/missing patch rejection, incorrect
unfiltered RCS hashes, recipe/version selection and exact toolkit export.
It compares the exported common recipes and configuration with their existing
owners without repeating their previously accepted source contracts.

`tests/selection.sh TOOLKIT NEW_WORK` executes the production selection blocks
with BSD make. External pkgsrc includes are omitted; it does not replace full
native recipe parsing. It allows the 90 shared-version recipes and rejects
four unprepared recipes and two old version overrides.

`tests/ffmpeg-vaapi.sh PATCHED_QTMULTIMEDIA NEW_WORK` executes the production
CMake VAAPI branch for six platform/metadata combinations. Target creation
is recorded by the fixture; no native library or multimedia playback is
claimed. The original non-Linux `va` branch calls an unavailable stub helper.

`tests/dependencies.sh NEW_WORK` checks common-media selection, old-provider rejection
and the Mesa version/built-in-library constraints through actual BSD make.

Package manifests, installed tools, QDoc with real LLVM 23, Qt plugins,
Wayland/OpenGL, codecs, and the complete Mobile workflow require target acceptance.
