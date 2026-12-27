# Plan a motion with MoveIt and OMPL

Build and install this CMake project in the target prefix. Run the check as a regular user.

```sh
cd /usr/pkg/share/ros_plan/data
ros_plan one_joint.urdf one_joint.srdf
```

The check uses RRTConnect and the MoveIt planning scene to plan a collision-free path.
It verifies at least 31 states and requires a collision at the blocked joint angle.
It does not command hardware.
