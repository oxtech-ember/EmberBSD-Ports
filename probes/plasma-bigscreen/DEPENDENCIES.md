# Bigscreen dependency source candidates

These recipes are source candidates. No new dependency package or GCC16 build
is accepted by this source preparation. Qt stays at the common 6.12.1 ABI.
The source pins and their verification limits are in `dependency-sources.json`.

## Qt WebEngine

The recipe imports the portability patches from pkgsrc
`fff4deb639a1a640476203c80f752fb77b6cb14b`, including its NetBSD backend.
Qt 6.12 has no `qtwebengine` submodule. Qt releases WebEngine separately as
6.140.x (Chromium 140). Version 6.140.1 is the latest stable release in the
official `qtwebengine` index; FreeBSD ports pair it with Qt 6.12.1.
The pkgsrc patches were written for 6.11 (Chromium 134). 1,169 of the 1,180
apply to 6.140.1 with zero fuzz. The recipe rebases six patches
(`cmake/Functions.cmake`, `configure.cmake`, `src/core/CMakeLists.txt`,
`build/config/compiler/BUILD.gn`, `ffmpeg/scripts/build_ffmpeg.py` and
`ui/gfx/font_util.cc`), moves the lzma SDK patch to its new `src/C` path and
drops two patches whose upstream code changed (`brotli/common/platform.h` and
the i386-only `ffmpeg/libavcodec/x86/cabac.h`). The Brotli header now includes
`sys/types.h` for the byte order; a build must confirm this on NetBSD.
Applying the set is verified on the real source. No compilation or target
configure ran for 6.140.1.

`WEBENGINE_VERSION` selects the source archive and package version.
`QTVERSION` selects the common Qt ABI. The upstream project sets its own module
version (`QT_REPO_MODULE_VERSION`, 6.140.1) in `.cmake.conf`. The PLIST uses
`QTMODULE_VERSION`, now `WEBENGINE_VERSION`, for those paths. The first package
step must confirm the library and private header names.
The downloaded archive matches the pinned pkgsrc BLAKE2s, SHA512 and exact
size. `sources.tsv` records the computed SHA256. The primary Qt server timed
out; a Qt-listed mirror supplied the identical verified source bytes.
This is not a release-signature verification.

The candidate retains fatal linker warnings. The Linux glibc requirement
remains active; NetBSD does not require glibc. The recipe selects common
FFmpeg 9 and removes the inherited forced Vulkan disable. Existing backend,
PDF, codec, audio and system-library settings otherwise remain visible.
These settings require real source configuration and compilation.

Apply `patches/patch-toolkit-qt-webengine-selection` with zero fuzz only to a
fresh prepared toolkit export, then overlay the complete recipe directory.
The normal toolkit exporter does not yet select this candidate. Updating its
registry and selection regression is a separate integration step.
No accepted Qt provider must be replaced before package and consumer checks.

## Required WebEngine generators and modules

The native generator is GNU gperf 3.3 from the existing pinned pkgsrc recipe.
Its archive matches the release-author SHA256. The old system gperf 3.0.3
is not selected. Its ordinary native package checks and complete upstream
`check` target pass. The installed generator passes the four-file package
integrity check. The package SHA256 is
`41c3323cf36332579eef4c778bd664be35d62e1fd68360185eb2e70342918419`.

Cross builds can set `EMBERBSD_WEBENGINE_NODE` to an absolute native Node.js
executable. Upstream executes that program and checks its version and 64-bit
architecture. This input does not change native builds or the default
pkgsrc Node 26 dependency. Keep the upstream checks enabled. The selected
Python 3.15 must also provide the required `html5lib` module.

Qt WebChannel 6.12.1 has a separate target recipe in this
source layer. It keeps the common Qt ABI and builds upstream tests. Its
archive matches the installed Homebrew source formula SHA256. Package and
target test acceptance remain separate from this source verification.

## BluezQt

The `net/kf6-bluez-qt` recipe supplies the client library and QML module
from KDE Frameworks 6.33.0. Its source patches select the platform byte order
and compile the radio-switch worker on Linux. ECM validates the supported
NetBSD, Darwin and Linux configurations. Set `KF6_BUILD_TESTING=ON` to build
the upstream tests. The archive matches the common Plasma toolkit registry.

The source also selects macOS byte-order definitions for native memory checks.
The explicit `macOS` metadata entry uses ECM's actual platform identifier.
An earlier native configuration passed with Qt 6.12.0, ECM 6.31.0, testing enabled and the
platform check enabled. The subsequent build was interrupted. No native test
invocation completed, and no complete native library or memory pass is accepted.
`check-bluezqt-native.py` provides the full source, QML and upstream-test runner
for a later permitted work directory. Only its Python syntax is checked here.

This client adaptation is not a native Bluetooth implementation. Upstream's
non-Linux rfkill state remains `Unknown`. NetBSD HCI `BTF_UP` and `BTF_RUNNING`
are adapter states, not hardware and software radio-block states. They must
not be relabelled as Linux rfkill states. The available HCI ioctl interface
also does not supply the BlueZ 5 ObjectManager, Adapter1, AgentManager1,
ProfileManager1, GATT and OBEX D-Bus services expected by the client.
The native service and radio-switch contract remain required work.

## KDE Connect

The KDE Gear 26.08.3 release manifest and its published signing key verify
the source archive. The target package still needs to supply and exercise the
`org.kde.kdeconnect` QML module and daemon used by Bigscreen.

## Source checks and build gates

Run `check-dependency-sources.py` with the pinned pkgsrc directory and verified
BluezQt archive. The check verifies source checksums, exact patch contexts,
unchanged Linux rfkill and codec source, the active Linux glibc requirement,
NetBSD/GNU GN selection, inherited WebEngine patches and recipe boundaries. It does not
compile source and is not a substitute for Cppcheck, Clang Static Analyzer,
ordinary GCC16 package checks or target execution. These checks remain pending
for the new candidates. The earlier accepted DeviceWatcher probe has its own
separate result and does not establish these dependencies.
