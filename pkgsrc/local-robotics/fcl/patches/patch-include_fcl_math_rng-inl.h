$NetBSD$

Include the declaration of assert in the header that uses it.
Origin: EmberBSD contributors (AI-assisted).

--- include/fcl/math/rng-inl.h.orig
+++ include/fcl/math/rng-inl.h
@@ -38,6 +38,7 @@
 #ifndef FCL_MATH_RNG_INL_H
 #define FCL_MATH_RNG_INL_H
 
+#include <cassert>
 #include "fcl/math/rng.h"
 
 namespace fcl
