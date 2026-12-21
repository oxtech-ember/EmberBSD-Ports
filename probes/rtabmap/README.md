# RTAB-Map recorded-data mapping

The shared, headless **RTAB-Map 0.24.2** profile uses the common Clang compiler with libc++ and the common
Eigen 5.0.1, Boost 1.93.0, OpenCV 5.0.0, PCL 1.15.1nb1, GTSAM 4.3.0,
SQLite 3.54.1, PNG 1.6.59 and libjpeg-turbo 3.2.0nb2 providers.
The [canonical package](../../pkgsrc/local-robotics/rtabmap) installs the core
and utilite shared libraries, headers, relocatable CMake exports and notices.
See [provenance](PROVENANCE.md), [validation](VALIDATION.md),
[source pin](sources.tsv) and [license](LICENSE).

The [recorded-map example](https://github.com/oxtech-ember/EmberBSD-Examples/tree/main/robotics/rtabmap-recorded-map)
imports twelve unchanged RGB/depth PNG pairs from TUM RGB-D `fr1/desk`, inserts
their recorded poses, saves a SQLite database, closes and reopens it, and
exports poses and a colored point cloud. A separate checker uses PNG, SQLite
and independent camera/quaternion arithmetic to check the exports.
This is mapping with supplied poses; it does not estimate camera motion.
The original recording is CC-BY-4.0 and is downloaded separately.

## Cross build

Use the fork's coherent AArch64 base sysroot and the LLVM libc++ runtime. Install
the exact dependency payloads into a writable copy of the common sysroot.
The [OpenCV package](../../pkgsrc/graphics/opencv) provides the shared
libraries, including the `flann` and `objdetect` closure.
The PCL provider adds `surface`, `segmentation` and `ml` to the earlier profile;
`geometry` and `2d` are header-only. [Codec helpers](codecs/README.md) reuse the
canonical PNG and pinned pkgsrc JPEG recipes. Base zlib remains the provider.

RTAB-Map generates database schema resources while building. An AArch64
executable cannot perform that step on the Linux host, so install the native
`local-robotics/rtabmap-res-tool` package from Ports first and pass its
`bin/rtabmap-res_tool`.

```sh
CROSS_JOBS=2 sh probes/rtabmap/cross-build.sh /absolute/cross-tools /absolute/sysroot \
  /absolute/rtabmap-0.24.2.tar.gz /absolute/native-prefix/bin/rtabmap-res_tool \
  /absolute/new-cross-work
```

`/absolute/cross-tools` is the Ports cross-tools directory whose `bin` holds
`aarch64--netbsd-clang`, `aarch64--netbsd-clang++` and `aarch64--netbsd-readelf`.

The cross builder verifies the archive, applies every canonical patch without
fuzz, records the actual compilation database, and checks the two AArch64 DSOs
and installed CMake exports for build-host paths. It stages under `/usr/pkg`.
The native resource generator is a build dependency and is not installed in
the selected library package. In pkgsrc, `local-robotics/rtabmap-res-tool`
builds it natively from the same source, distinfo and patches; a cross
`local-robotics/rtabmap` build takes it as a `TOOL_DEPENDS` package and needs
no build-host setting. `tests/res-tool-package.sh` checks that wiring.

## Native control and target acceptance

```sh
JOBS=1 sh probes/rtabmap/build.sh /absolute/common-prefix /absolute/new-native-work /absolute/ports-distdir
sh probes/rtabmap/test.sh /absolute/new-native-work /absolute/patched-opencv-source
sh probes/rtabmap/run-target.sh /absolute/packages /absolute/target-tests /absolute/new-results
```

The first two commands require native EmberBSD/NetBSD and the exact installed
dependencies. They use `COMMON_PREFIX/bin/clang` and `clang++` (or `CC`
and `CXX`) with libc++; the archives come from the Ports DISTDIR after
`make fetch` in `local-robotics/rtabmap`. The target runner requires EmberBSD AArch64 and a disposable
package database. It installs sixteen real packages, including the LLVM
libunwind, libc++abi and libc++ runtimes, checks loaded libraries,
runs the analytic and recorded mapping scenarios, protects dependencies from
premature deletion, removes all packages, reinstalls them and repeats mapping.
It also runs the selected PCL, OpenCV, PNG/JPEG and SQLite checks and the local
thread, dynamic-loader, compression and private-index regressions.

The analytic contract generates six views with deterministic feature identities,
then reopens the map for localization. A known view must recover its 20 cm
world position despite a 25 cm supplied pose error. Empty observations must
not produce recognition, and read-only localization must not grow the database. This isolates
mapping, persistence and localization from feature detection. The recorded
example additionally exercises real ORB features and PNG database storage.

GTSAM is the graph solver. Qt, ROS, OpenMP, device capture, Python bindings and
optional GPL/noncommercial algorithms are disabled. OpenCV's upstream build
does use Python for code generation. The bundled utilite remains LGPL-3.0-or-later;
the package is not an all-BSD stack. Native memory analysis and target QEMU
execution are separate checks. Physical sensors, calibration, autonomous
navigation, long-running map growth and real-time performance remain untested.

The common SQLite migration requires a fresh RTABMap build and installed
consumer check. Existing validation records apply to their recorded inputs.
