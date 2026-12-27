$NetBSD$

Include the declaration of assert in the header that uses it.
Origin: EmberBSD contributors (AI-assisted).

--- include/fcl/geometry/shape/convex-inl.h.orig
+++ include/fcl/geometry/shape/convex-inl.h
@@ -39,6 +39,7 @@
 #ifndef FCL_SHAPE_CONVEX_INL_H
 #define FCL_SHAPE_CONVEX_INL_H
 
+#include <cassert>
 #include <map>
 #include <set>
 #include <utility>
