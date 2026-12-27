$NetBSD$

Include the declaration of assert in the header that uses it.
Origin: EmberBSD contributors (AI-assisted).

--- include/fcl/broadphase/default_broadphase_callbacks.h.orig
+++ include/fcl/broadphase/default_broadphase_callbacks.h
@@ -37,6 +37,7 @@
 #ifndef FCL_BROADPHASE_DEFAULTBROADPHASECALLBACKS_H
 #define FCL_BROADPHASE_DEFAULTBROADPHASECALLBACKS_H
 
+#include <cassert>
 #include "fcl/narrowphase/collision.h"
 #include "fcl/narrowphase/collision_request.h"
 #include "fcl/narrowphase/collision_result.h"
