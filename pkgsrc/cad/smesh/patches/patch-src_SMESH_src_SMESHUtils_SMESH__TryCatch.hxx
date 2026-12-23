$NetBSD$

Use OCCT 8 exception type reporting.

--- src/SMESH/src/SMESHUtils/SMESH_TryCatch.hxx.orig
+++ src/SMESH/src/SMESHUtils/SMESH_TryCatch.hxx
@@ -77,5 +77,5 @@
   {                                                                     \
     SMESH_Comment text("OCCT Exception: ");                             \
-    text << ": " << ex.DynamicType()->Name();                           \
+    text << ": " << ex.ExceptionType();                           \
     if ( ex.GetMessageString() && strlen( ex.GetMessageString() ))      \
       text << ": " << ex.GetMessageString();                            \
