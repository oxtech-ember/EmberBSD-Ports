$NetBSD$

Include the declaration of assert in the header that uses it.
Origin: EmberBSD contributors (AI-assisted).

--- include/fcl/math/motion/taylor_model/taylor_model-inl.h.orig
+++ include/fcl/math/motion/taylor_model/taylor_model-inl.h
@@ -41,6 +41,7 @@
 #ifndef FCL_CCD_TAYLOR_MODEL_INL_H
 #define FCL_CCD_TAYLOR_MODEL_INL_H
 
+#include <cassert>
 #include "fcl/math/motion/taylor_model/taylor_model.h"
 
 namespace fcl
