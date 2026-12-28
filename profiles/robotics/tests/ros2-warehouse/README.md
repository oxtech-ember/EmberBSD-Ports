# Store a MoveIt planning scene

Install `local-robotics/warehouse-ros-sqlite` and `local-robotics/moveit-msgs`.
Use the [ROS 2 environment](../ros2/). Build this project with the SDK and run
`ros_warehouse` on the target as an unprivileged user.

The check loads the SQLite plugin through the standard warehouse loader. It
writes a scene, closes the connection, opens it again, queries the scene by
name and removes it. The test uses a temporary file under `/tmp`.
