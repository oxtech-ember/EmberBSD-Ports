$NetBSD$

Use OCCT 8 NCollection expression variable arrays.

--- src/SMESH/src/StdMeshers/StdMeshers_Distribution.hxx.orig
+++ src/SMESH/src/StdMeshers/StdMeshers_Distribution.hxx
@@ -35,5 +35,6 @@
 #include <math_Function.hxx>
 #include <ExprIntrp_GenExp.hxx>
-#include <Expr_Array1OfNamedUnknown.hxx>
+#include <Expr_NamedUnknown.hxx>
+#include <NCollection_Array1.hxx>
 #include <TColStd_Array1OfReal.hxx>

@@ -101,5 +102,5 @@
 private:
   Handle(ExprIntrp_GenExp)    myExpr;
-  Expr_Array1OfNamedUnknown   myVars;
+  NCollection_Array1<occ::handle<Expr_NamedUnknown>> myVars;
   TColStd_Array1OfReal        myValues;
 };
