# Check the installed ROS 2 extensions

Select `local-robotics/robot-state-publisher`, `local-robotics/robot-localization`,
`local-robotics/nav2` and `local-robotics/ros2-control`.
Use the [ROS 2 client instructions](../ros2/) with this source directory.
Install the five executables on the target. Use the same environment and run

```sh
rostree && rosstate && rosnav && roscontrol && roscomponents
```

The checks read a fixed URDF joint over a ROS topic, predict motion with
the Kalman filter, and reject an invalid CPU number. Nav2 loads a test
map and plans a route through a gap. The component manager loads the registered
components of the map server, AMCL, behaviors, velocity smoother and
collision monitor. It leaves their lifecycle states unconfigured.
The controller manager uses mock hardware. The checks do not drive
motors or measure real-time deadlines.

Run the affinity check separately with permission to set CPU affinity.
The default EmberBSD policy grants this permission to root.
The test sets CPU 0 and then clears the affinity restriction.

```sh
rosstate --affinity
```
