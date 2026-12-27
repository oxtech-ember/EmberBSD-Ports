# Check ROS 2 wheel control and laser scans

Select `local-robotics/ros2-controllers`, `local-robotics/pointcloud-to-laserscan`
and `local-robotics/rmw-cyclonedds-cpp`. Use the [client setup](../ros2/)
with this source directory. Install the two executables and the parameter
file on the target. Run as an ordinary user with an active loopback interface.

```sh
rosscan
rosdrive /usr/pkg/share/rosdrive/drive.yaml
```

The scan test publishes a point cloud. It checks the nearest return,
the empty angular bin and the frame ID. The drive test loads both plugins
through the controller manager. It checks wheel feedback and odometry
for straight travel, rotation and a stop after the command timeout.
The test uses the generic hardware simulator. It does not connect to motors.
