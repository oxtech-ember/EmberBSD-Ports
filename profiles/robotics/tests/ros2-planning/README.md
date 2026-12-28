# Plan a motion with MoveIt and OMPL

This project keeps the standalone `ros_plan MODEL.urdf MODEL.srdf` interface.
It also builds `ros_plan_core`, which returns the collision-checked 31-state
route for the shared one-joint fixture. The execution check uses this same
library and the fixture files installed below `share/ros_plan/data`.

```sh
cd /usr/pkg/share/ros_plan/data
ros_plan one_joint.urdf one_joint.srdf
```

The positive route runs from joint1=0.4 to joint1=1.0. The planner checks the
route against a synthetic obstacle and verifies collision at joint1=0.
