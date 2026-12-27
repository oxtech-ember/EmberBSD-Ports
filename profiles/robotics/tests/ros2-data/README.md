# Test image transport and MCAP storage

Install the packages in the [robotics profile](../../README.md) for both tests.
Configure this directory with the SDK CMake toolchain and build the project.
Run the installed programs on EmberBSD with the ROS package prefix in
`AMENT_PREFIX_PATH`. The default prefix is `/usr/pkg`.

* `rosimage` publishes one BGR pixel with the raw transport. It subscribes
  to the topic, converts the image to RGB and checks the three bytes.
  Bring up the loopback interface before the test.
* `rosrecord` writes a string to a temporary MCAP recording, reopens the
  recording and compares the message. It removes its test directory on exit.

Both programs return zero on success.
For a native build, run these commands from the Ports root.

```sh
cmake -S profiles/robotics/tests/ros2-data -B build/ros2-data
cmake --build build/ros2-data
AMENT_PREFIX_PATH=/usr/pkg RMW_IMPLEMENTATION=rmw_cyclonedds_cpp \
    ctest --test-dir build/ros2-data --output-on-failure
```
