$NetBSD$

Include the declaration of assert in the header that uses it.
Origin: EmberBSD contributors (AI-assisted).

--- include/fcl/narrowphase/detail/traversal/distance/mesh_conservative_advancement_traversal_node-inl.h.orig
+++ include/fcl/narrowphase/detail/traversal/distance/mesh_conservative_advancement_traversal_node-inl.h
@@ -38,6 +38,7 @@
 #ifndef FCL_TRAVERSAL_MESHCONSERVATIVEADVANCEMENTTRAVERSALNODE_INL_H
 #define FCL_TRAVERSAL_MESHCONSERVATIVEADVANCEMENTTRAVERSALNODE_INL_H
 
+#include <cassert>
 #include "fcl/narrowphase/detail/traversal/distance/mesh_conservative_advancement_traversal_node.h"
 
 #include "fcl/math/bv/RSS.h"
