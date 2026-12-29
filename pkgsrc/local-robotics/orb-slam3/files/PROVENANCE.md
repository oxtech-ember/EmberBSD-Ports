# ORB-SLAM3 package provenance

The package uses the latest official ORB-SLAM3 release, `v1.0-release`
(published 2021-12-22), from the UZ-SLAMLab upstream repository. Its tarball
checksum and size are recorded in `distinfo`. The headless CMake integration
and `patch-headless-modern-dependencies` are the EmberBSD adaptation from the
existing `probes/orb-slam3` profile; the patch is path-normalized for pkgsrc
and pinned by SHA1. The CMake integration resolves OpenCV, Eigen, Boost and
OpenSSL through normal CMake package discovery rooted by the Ports buildlink;
it has no version or build-prefix pin. The private shared libraries use
`$ORIGIN` RPATH so their linkage does not depend on the package install path.

The source is GPL-3.0. ORB-SLAM3's forked DBoW2 and g2o and bundled Sophus
notices are installed separately with the source license. DBoW2 and DLib
notices are fetched from pinned upstream revisions and checked by `distinfo`.
The DBoW2/DLib license adds a requirement to notify the original author of
redistribution; the full notices are installed verbatim and that obligation is
not represented by the generic `modified-bsd` identifier alone. The bundled
forked DBoW2/g2o code is retained because it is the implementation
used by this ORB-SLAM3 release; OpenCV, Eigen, Boost and OpenSSL use the
existing common Ports packages.
