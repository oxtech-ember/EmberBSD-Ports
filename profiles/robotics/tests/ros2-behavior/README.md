# Exercise the ROS 2 tree execution server

Select `local-robotics/behaviortree-ros2` and `local-robotics/rmw-cyclonedds-cpp`.
Use the [ROS 2 client setup](../ros2/) with this directory.
Run `rosbehavior` as an ordinary user with an active loopback interface.

The client submits two trees to the server. The test checks the successful
result, the abort result and the ROS status of each tree. It also checks
that the server can exit after the last action. No robot is required.
