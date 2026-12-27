$NetBSD$

Include the declaration of assert in the header that uses it.
Origin: EmberBSD contributors (AI-assisted).

--- include/fcl/narrowphase/detail/primitive_shape_algorithm/capsule_capsule-inl.h.orig
+++ include/fcl/narrowphase/detail/primitive_shape_algorithm/capsule_capsule-inl.h
@@ -38,6 +38,7 @@
 #ifndef FCL_NARROWPHASE_DETAIL_CAPSULECAPSULE_INL_H
 #define FCL_NARROWPHASE_DETAIL_CAPSULECAPSULE_INL_H
 
+#include <cassert>
 #include "fcl/narrowphase/detail/primitive_shape_algorithm/capsule_capsule.h"
 
 namespace fcl
