# OpenCV, Eigen and gpsd native probe

Use the [installed package checks](../field-libs.md) to test gpsd in an SDK
sysroot. This standalone native probe builds OpenCV, Eigen and gpsd from the
archives pinned in [sources.tsv](sources.tsv). Its installation is private
to the probe. The native gpsd build exercises the C API only.

## Sources and dependencies

[sources.tsv](sources.tsv) records the original upstream archives and SHA256.
The source labels remain unchanged. OpenCV uses Apache-2.0; Eigen uses MPL-2.0
with additional notices listed in `COPYING.README`; gpsd uses BSD-2-Clause.
The build preserves their license files. Our probe and tests are MIT-licensed
and AI-assisted. [PROVENANCE.md](PROVENANCE.md) describes the local OpenCV
NetBSD AArch64 CPU-detection patch and its regression test.

The native build uses a C/C++ compiler, CMake, Ninja, curl, pkg-config and
SCons 4 with Python. Set `SCONS` if the executable is named differently from
`scons-3.15`. The standalone build excludes Python bindings, GUI clients and
shared-memory position export. The packaged gpsd includes the Python bindings.

OpenCV includes `core`, `imgproc`, `imgcodecs`, `features`, `geometry`, `calib`
and their required dependencies. It uses Eigen 5.0.1 and the native CPU path.
The profile excludes GUI, video backends, GPU/OpenCL/Vulkan, DNN and optional
external image codecs. PPM encoding/decoding is tested. This does not establish
PNG/JPEG, camera acquisition, all OpenCV modules or accelerated inference.

## Build and test

Use a fresh absolute work directory without whitespace, outside this checkout.
The script refuses an existing directory. Root is not required when building
into a writable private directory. Run the daemon tests in a disposable lab
VM with active loopback and ptyfs mounted on `/dev/pts`. A normal multi-user
boot provides this; a single-user guest needs its ordinary ptyfs preparation.
Upstream gpsd attaches NTP shared-memory segments at startup, even for a PTY;
it does not publish simulated PTY time into those segments.

```sh
export PATH=/usr/pkg/bin:/usr/pkg/sbin:/usr/bin:/usr/sbin:/bin:/sbin
work=/var/tmp/ember-robotics-foundations
sh probes/robotics-foundations/build.sh "$work"
sh probes/robotics-foundations/test.sh "$work"
```

The optional second argument to `build.sh` is a directory containing all three
pinned archives. Every hash is checked before any archive is extracted.
`JOBS=1` is the default for limited-memory guests. Full stage logs remain in
`WORK/logs`; installation is `WORK/install`. A failing stage preserves its
exit status and prints its log tail. Reuse of an existing build directory is
not presented as a clean rebuild.

`test.sh` compiles consumers against the installed CMake/pkg-config metadata,
requires exact versions, runs CTest and records dynamic linkage. It checks:

- Eigen dense/sparse solve residuals, SVD reconstruction, rank-deficient
  input, rotation/translation and the inverse transform, tolerance 1e-12.
- OpenCV lossless PPM round trip, exact segmentation area/centroid, edges,
  ORB extraction and self-matching, camera pose recovery (1e-6), Eigen
  conversions, malformed and empty image rejection.
- A real gpsd child receiving synthetic NMEA on a newly allocated PTY, read
  through installed libgps: 3D fix/altitude, invalid-checksum rejection,
  explicit loss of fix and a new recovered position.
- A missing daemon or missing input must fail within the deadline. The harness stops only its
  own child and closes its PTY; no persistent daemon or device is configured.
- Build guards reject an existing work tree, a corrupt archive before extraction
  and zero build parallelism.

The build also runs upstream gpsd `scons check` for this configuration. With
Python bindings disabled, upstream's Python daemon-replay tests are omitted;
our C PTY test supplies the explicit installed-daemon scenario. NMEA2000/CAN
regression needs a separate CAN environment and is not established here.

## Validation boundary

The source probe exercises selected installed workflows only. Run the native
suite again when changing its source pins. A successful check of the packaged
gpsd daemon and clients does not qualify the standalone three-library build.

The initial unpatched OpenCV library aborted at startup. The local CPU-baseline
patch fixed that regression without disabling NEON or the baseline guard.
Optional ARM extensions remain unadvertised. OpenCV resolved Eigen 5.0.1 and
system zlib 1.3.1; `ldd` resolved the installed OpenCV/gpsd libraries and base
system libraries with no missing dependency. Required module dependencies also
built `flann`, `objdetect` and `stereo`; their complete APIs are not covered.

Synthetic images and NMEA establish software behavior only. Physical cameras/GNSS receivers,
USB/Bluetooth transport, PPS timing, real-time deadlines, SMP stability and
other boards require separate evidence. The probe never configures hardware.

The general design and validation plan are in
[docs/robotics-foundations](../../docs/robotics-foundations/design.md).

## Reuse the shared media OpenCV provider

Use a single OpenCV 5 installation for robotics and media on the same target.
The consumer compares the runtime version with its headers. For a native
[media build](../media/README.md), select its installation explicitly.

```sh
OPENCV_PREFIX=/var/tmp/ember-media/install \
TEST_BUILD="$work/test-shared-opencv" \
sh probes/robotics-foundations/test.sh "$work"
```

Use a fresh `TEST_BUILD` for the dependency transition. The test records the
selected prefix and requires its OpenCV runtime linkage. Eigen and gpsd still
come from `WORK/install`. Keep those files when retiring the old OpenCV installation.
