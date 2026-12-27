# Check the installed ROS 2 extensions

Select `local-robotics/robot-state-publisher`, `local-robotics/robot-localization`,
`local-robotics/nav2` and `local-robotics/ros2-control`.
Use the [ROS 2 client instructions](../ros2/) with this source directory.
Install the four executables on the target. Use the same environment and run

```sh
rostree && rosstate && rosnav && roscontrol
```

The checks read a fixed URDF joint over a ROS topic, predict motion with
the Kalman filter, set and restore thread affinity, and plan a route through
a gap. The controller manager loads the mock hardware plugin. It does not
start a physical actuator or check real-time deadlines.
