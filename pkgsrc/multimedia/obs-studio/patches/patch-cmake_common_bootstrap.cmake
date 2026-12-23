$NetBSD$

Accept imported single-configuration packages, including Mbed TLS.
Origin: EmberBSD (AI-assisted).

--- cmake/common/bootstrap.cmake.orig
+++ cmake/common/bootstrap.cmake
@@ -11,4 +11,5 @@
     MinSizeRel
     None
+    NOCONFIG
     ""
 )
@@ -19,4 +20,5 @@
     RelWithDebInfo
     None
+    NOCONFIG
     ""
 )
@@ -27,4 +29,5 @@
     MinSizeRel
     None
+    NOCONFIG
     ""
 )
