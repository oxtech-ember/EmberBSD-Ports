$NetBSD$

Include the terminate declarations and remove the obsolete unexpected handler in C++17.
Origin: EmberBSD (AI-assisted).

--- src/Kernel/src/Utils/Utils_ExceptHandlers.hxx.orig
+++ src/Kernel/src/Utils/Utils_ExceptHandlers.hxx
@@ -32,21 +32,8 @@
 #include "SALOME_Utils.hxx"

+#include <exception>
 #include <stdexcept>

 typedef void (*PVF)();
-
-class UTILS_EXPORT Unexpect { //save / retrieve unexpected exceptions treatment
-  PVF old;
-  public :
-#ifndef WIN32
-    Unexpect( PVF f ) 
-      { old = std::set_unexpected(f); }
-  ~Unexpect() { std::set_unexpected(old); }
-#else
-    Unexpect( PVF f ) 
-      { old = ::set_unexpected(f); }
-  ~Unexpect() { ::set_unexpected(old); }
-#endif
-};

 class UTILS_EXPORT Terminate {//save / retrieve terminate function
