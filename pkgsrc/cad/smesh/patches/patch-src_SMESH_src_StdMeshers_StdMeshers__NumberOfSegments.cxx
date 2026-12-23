$NetBSD$

Use OCCT 8 NCollection expression variable arrays.

--- src/SMESH/src/StdMeshers/StdMeshers_NumberOfSegments.cxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_NumberOfSegments.cxx
@@ -36,5 +36,4 @@

 #include <ExprIntrp_GenExp.hxx>
-#include <Expr_Array1OfNamedUnknown.hxx>
 #include <Expr_NamedUnknown.hxx>
 #include <TColStd_Array1OfReal.hxx>
