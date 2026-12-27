$NetBSD$

Include the declaration of assert in the header that uses it.
Origin: EmberBSD contributors (AI-assisted).

--- include/fcl/narrowphase/detail/primitive_shape_algorithm/plane-inl.h.orig
+++ include/fcl/narrowphase/detail/primitive_shape_algorithm/plane-inl.h
@@ -38,6 +38,7 @@
 #ifndef FCL_NARROWPHASE_DETAIL_PLANE_INL_H
 #define FCL_NARROWPHASE_DETAIL_PLANE_INL_H
 
+#include <cassert>
 #include "fcl/narrowphase/detail/primitive_shape_algorithm/plane.h"
 
 namespace fcl
