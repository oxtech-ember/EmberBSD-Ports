$NetBSD$

Include the declaration of assert in the header that uses it.
Origin: EmberBSD contributors (AI-assisted).

--- include/fcl/geometry/octree/octree-inl.h.orig
+++ include/fcl/geometry/octree/octree-inl.h
@@ -38,6 +38,7 @@
 #ifndef FCL_OCTREE_INL_H
 #define FCL_OCTREE_INL_H
 
+#include <cassert>
 #include "fcl/geometry/octree/octree.h"
 
 #include "fcl/config.h"
