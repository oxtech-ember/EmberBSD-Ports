# ORB-SLAM3 Ports overlay

Package source: upstream `v1.0-release`; shared dependency baseline OpenCV
5.1.0, Eigen 5.0.1, Boost and OpenSSL. The recipe extracts only
source, public headers, the vocabulary and the RGB-D calibration example from
the large release archive. It does not carry a copied source tree.

The package uses `$ORIGIN` for its private DBoW2/g2o shared libraries and does
not embed the build prefix in exported CMake targets or dependency checks. The
installed C++ consumer is `examples/robotics/orb-slam3-rgbd`. It exercises RGB-D
initialization, tracking, shutdown and trajectory export in the existing probe.
Package installation/build acceptance is still for the Ports owner.
