# Mapping library checks

Origin: EmberBSD (AI-assisted).

This small CMake consumer checks installed GTSAM, PCL and RTAB-Map interfaces.
It uses only their public CMake targets and headers.

- `mapping-pose2`: optimize a three-pose graph and compare each pose with its
  known solution.
- `mapping-pcl-filter`: remove an out-of-range point and an invalid point,
  then check two voxel centroids against analytic values.
- `mapping-rtabmap-map`: write a synthetic RGB-D observation to an RTAB-Map
  database, reopen the map, and verify the stored image and metric depth.

Install the three mapping packages in the [robotics profile](../../README.md).
For a native build on EmberBSD, run these commands from the Ports root.

```sh
cmake -S profiles/robotics/tests/mapping -B build/mapping
cmake --build build/mapping
ctest --test-dir build/mapping --output-on-failure
```

For a cross build, select the SDK CMake toolchain and target sysroot.
Install the three executables on the target. Run them there with a writable `/tmp`.
