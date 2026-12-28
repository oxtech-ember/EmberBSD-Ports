# Execute and cancel a planned ROS 2 trajectory

This standalone CMake check consumes `ros_plan_core` and the URDF/SRDF fixtures
from the sibling `ros2-planning` project. It runs an in-process
`controller_manager` with `joint_trajectory_controller` and
`mock_components/GenericSystem`.

Install the common planner and execution check into the target prefix, then
run:

```sh
ros_plan /usr/pkg/share/ros_plan/data/one_joint.urdf \
  /usr/pkg/share/ros_plan/data/one_joint.srdf
ros_motion /usr/pkg/share/ros_plan/data \
  /usr/pkg/share/ros2_execution/data/motion.yaml
```

`ros_motion` sends the shared collision-checked route through the real
`FollowJointTrajectory` action. It then sends the reverse route, observes joint
feedback after movement and cancels the active goal. The virtual system starts
at joint1=0.4 using the URDF state interface initial value. No launch file or
physical hardware is used.
