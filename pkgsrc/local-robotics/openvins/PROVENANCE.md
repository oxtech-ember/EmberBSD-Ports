# OpenVINS source provenance

The recipe pins the release commit. See `files/SOURCE` for its origin and
`distinfo` for the archive and patch checksums.

The package builds the ROS-free upstream MSCKF library and simulation tools.
It uses the common Eigen, OpenCV, Boost and Ceres
packages. Ceres is required by the upstream initializer. The accepted upstream
Ceres Manifold change is retained. Local OpenCV 5 include changes and CMake
dependency selection preserve the estimator algorithms. The unused 376 MiB
`ov_data` directory is excluded during extraction.

OpenVINS is GPL-3.0-or-later. The upstream `LICENSE` and the matplotlibcpp
MIT notice are installed. The independent installed-consumer regression is
MIT licensed. No patch has been submitted to or accepted by upstream.
