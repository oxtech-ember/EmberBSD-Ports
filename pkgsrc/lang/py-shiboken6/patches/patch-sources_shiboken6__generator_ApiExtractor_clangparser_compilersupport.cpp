$NetBSD$

Resolve the compiler next to the installed generator. The compiler used
to build the generator is a temporary pkgsrc wrapper.

--- sources/shiboken6_generator/ApiExtractor/clangparser/compilersupport.cpp.orig
+++ sources/shiboken6_generator/ApiExtractor/clangparser/compilersupport.cpp
@@ -9,4 +9,5 @@
 #include <reporthandler.h>

+#include <QtCore/qcoreapplication.h>
 #include <QtCore/qdebug.h>
 #include <QtCore/qdir.h>
@@ -362,5 +363,5 @@
 {
 #ifdef CMAKE_CXX_COMPILER
-    return QString::fromLocal8Bit(CMAKE_CXX_COMPILER);
+    return QCoreApplication::applicationDirPath() + "/clang++"_L1;
 #else
     return {};
