$NetBSD$

Include the declaration of assert in the header that uses it.
Origin: EmberBSD contributors (AI-assisted).

--- include/fcl/narrowphase/distance-inl.h.orig
+++ include/fcl/narrowphase/distance-inl.h
@@ -38,6 +38,7 @@
 #ifndef FCL_DISTANCE_INL_H
 #define FCL_DISTANCE_INL_H
 
+#include <cassert>
 #include "fcl/narrowphase/distance.h"
 
 #include "fcl/narrowphase/collision.h"
