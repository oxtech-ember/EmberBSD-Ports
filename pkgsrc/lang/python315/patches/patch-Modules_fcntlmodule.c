$NetBSD$

Origin: EmberBSD contributors (AI-assisted), local patch.
NetBSD provides extended fcntl owner commands and process owner types without
providing the thread owner type. Expose the constants available in the headers.

--- Modules/fcntlmodule.c.orig
+++ Modules/fcntlmodule.c
@@ -679,11 +679,19 @@
 #endif
 
 #ifdef F_GETOWN_EX
-    // since Linux 2.6.32
     if (PyModule_AddIntMacro(m, F_GETOWN_EX)) return -1;
+#endif
+#ifdef F_SETOWN_EX
     if (PyModule_AddIntMacro(m, F_SETOWN_EX)) return -1;
+#endif
+/* glibc declares the owner types as enum values with F_GETOWN_EX. */
+#if defined(F_OWNER_TID) || (defined(__GLIBC__) && defined(F_GETOWN_EX))
     if (PyModule_AddIntMacro(m, F_OWNER_TID)) return -1;
+#endif
+#if defined(F_OWNER_PID) || (defined(__GLIBC__) && defined(F_GETOWN_EX))
     if (PyModule_AddIntMacro(m, F_OWNER_PID)) return -1;
+#endif
+#if defined(F_OWNER_PGRP) || (defined(__GLIBC__) && defined(F_GETOWN_EX))
     if (PyModule_AddIntMacro(m, F_OWNER_PGRP)) return -1;
 #endif
 #ifdef F_GET_RW_HINT
