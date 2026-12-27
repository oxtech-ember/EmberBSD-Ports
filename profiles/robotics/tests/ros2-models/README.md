# Model and occupancy map checks

Build this CMake project against the target prefix. Install the executable
and its data directory on the target. Run the check as a regular user.

```sh
ros_models file:///usr/pkg/share/ros_models/minimal.urdf file:///usr/pkg/share/ros_models/minimal.srdf
```

The check uses the ROS resource loader. It parses a one-joint model and checks
the semantic group, samples bounded numbers, and uses an aligned Eigen vector.
It checks a convex hull and the bounds of a Bullet sphere.
It encodes an OctoMap tree in a ROS message and decodes it.
