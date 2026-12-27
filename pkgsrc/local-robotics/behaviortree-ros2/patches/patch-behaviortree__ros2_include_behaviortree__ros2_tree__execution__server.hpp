$NetBSD$

Describe the installed server without the optional monitor.
Origin: EmberBSD contributors (AI-assisted).

--- behaviortree_ros2/include/behaviortree_ros2/tree_execution_server.hpp.orig
+++ behaviortree_ros2/include/behaviortree_ros2/tree_execution_server.hpp
@@ -32,8 +32,6 @@
  *
  * These are named in the ROS2 node's parameters, see
  * @link bt_executor_parameters.md @endlink
- *
- * A `BT::Groot2Publisher` is included inside (see BehaviorTree.CPP for more information).
  *
  * It can be customized by overriding its virtual functions.
  */
