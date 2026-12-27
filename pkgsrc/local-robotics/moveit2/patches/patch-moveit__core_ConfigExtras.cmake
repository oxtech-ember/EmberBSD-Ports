$NetBSD$

Load the relocatable Bullet package target for exported MoveIt dependencies.
Origin: EmberBSD contributors (AI-assisted).

--- moveit_core/ConfigExtras.cmake.orig
+++ moveit_core/ConfigExtras.cmake
@@ -1,4 +1,6 @@
 # Extras module needed for dependencies to find boost components
+
+find_package(Bullet CONFIG REQUIRED)
 
 find_package(
   Boost CONFIG REQUIRED
