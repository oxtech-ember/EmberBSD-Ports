# ROS 2 perception and mapping checks

Origin: EmberBSD contributors (AI-assisted).

Install the target packages for `depth-image-proc`, `pcl-ros` and
`rtabmap-ros` from the [robotics profile](../../README.md).
Use the CMake packages in the same target prefix.
Run these checks with a writable home directory and an active loopback interface.
Choose a ROS domain that no robot or other test uses.

```sh
export AMENT_PREFIX_PATH=/usr/pkg
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_DOMAIN_ID=41
cmake -S profiles/robotics/tests/perception -B build/perception \
    -DCMAKE_PREFIX_PATH="$AMENT_PREFIX_PATH"
cmake --build build/perception --parallel
ctest --test-dir build/perception --output-on-failure
```

For a cross build, use the SDK toolchain for the target sysroot.
Transfer the two executables to the target. Run them there with the same ROS environment.

- `rosperception` sends camera calibration and a depth image to the XYZ component.
  It checks the optical ray, invalid depth, metric scale and a translation in PCL.
  It also checks the optional distance field for a maximum-range return.
- `rosslam` loads the SLAM component from the installed ament index.
  It sends a synthetic scan with matching odometry and a frame transform and requests the pose graph.
  It uses an in-memory map and leaves the user's database intact.

These checks use synthetic input. Test camera timing, calibration and
localization accuracy separately with the hardware.
