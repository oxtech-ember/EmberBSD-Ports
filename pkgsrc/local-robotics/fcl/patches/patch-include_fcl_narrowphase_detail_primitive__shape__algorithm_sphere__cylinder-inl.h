$NetBSD$

Include the declaration of assert in the header that uses it.
Origin: EmberBSD contributors (AI-assisted).

--- include/fcl/narrowphase/detail/primitive_shape_algorithm/sphere_cylinder-inl.h.orig
+++ include/fcl/narrowphase/detail/primitive_shape_algorithm/sphere_cylinder-inl.h
@@ -37,6 +37,7 @@
 #ifndef FCL_NARROWPHASE_DETAIL_SPHERECYLINDER_INL_H
 #define FCL_NARROWPHASE_DETAIL_SPHERECYLINDER_INL_H
 
+#include <cassert>
 #include "fcl/narrowphase/detail/primitive_shape_algorithm/sphere_cylinder.h"
 
 namespace fcl {
