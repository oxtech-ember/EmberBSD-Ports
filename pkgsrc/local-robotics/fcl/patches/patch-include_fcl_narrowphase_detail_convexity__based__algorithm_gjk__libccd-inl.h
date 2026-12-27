$NetBSD$

Include the declaration of assert in the header that uses it.
Origin: EmberBSD contributors (AI-assisted).

--- include/fcl/narrowphase/detail/convexity_based_algorithm/gjk_libccd-inl.h.orig
+++ include/fcl/narrowphase/detail/convexity_based_algorithm/gjk_libccd-inl.h
@@ -38,6 +38,7 @@
 #ifndef FCL_NARROWPHASE_DETAIL_GJKLIBCCD_INL_H
 #define FCL_NARROWPHASE_DETAIL_GJKLIBCCD_INL_H
 
+#include <cassert>
 #include "fcl/narrowphase/detail/convexity_based_algorithm/gjk_libccd.h"
 #include "fcl/narrowphase/detail/failed_at_this_configuration.h"
 
