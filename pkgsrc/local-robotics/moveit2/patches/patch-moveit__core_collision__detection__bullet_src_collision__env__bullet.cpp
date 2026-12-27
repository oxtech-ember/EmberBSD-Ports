$NetBSD$

FindBullet supplies the directory that contains the Bullet headers.
Origin: EmberBSD contributors (AI-assisted).

--- moveit_core/collision_detection_bullet/src/collision_env_bullet.cpp.orig
+++ moveit_core/collision_detection_bullet/src/collision_env_bullet.cpp
@@ -39,7 +39,7 @@
 #include <moveit/collision_detection_bullet/bullet_integration/ros_bullet_utils.hpp>
 #include <moveit/collision_detection_bullet/bullet_integration/contact_checker_common.hpp>
 #include <functional>
-#include <bullet/btBulletCollisionCommon.h>
+#include <btBulletCollisionCommon.h>
 #include <rclcpp/logger.hpp>
 #include <rclcpp/logging.hpp>
 
