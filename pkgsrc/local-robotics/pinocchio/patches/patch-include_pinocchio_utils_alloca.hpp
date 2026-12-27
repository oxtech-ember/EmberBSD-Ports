$NetBSD$

NetBSD declares alloca in stdlib.h.
Origin: EmberBSD contributors (AI-assisted).

--- include/pinocchio/utils/alloca.hpp.orig
+++ include/pinocchio/utils/alloca.hpp
@@ -6,6 +6,8 @@
 // IWYU pragma: begin_keep
 #ifdef _WIN32
   #include <malloc.h>
+#elif defined(__NetBSD__)
+  #include <stdlib.h>
 #else
   #include <alloca.h>
 #endif
