$NetBSD$

Use OCCT 8 exception constructors instead of removed static Raise methods.

--- src/Geom/src/GEOMUtils/GEOMUtils_TrsfCurve2d.cxx.orig
+++ src/Geom/src/GEOMUtils/GEOMUtils_TrsfCurve2d.cxx
@@ -279,5 +279,5 @@
 gp_Lin2d GEOMUtils::TrsfCurve2d::Line() const
 {
-  Standard_NoSuchObject::Raise();
+  throw Standard_NoSuchObject();

   return gp_Lin2d();
@@ -290,5 +290,5 @@
 gp_Circ2d  GEOMUtils::TrsfCurve2d::Circle() const
 {
-  Standard_NoSuchObject::Raise();
+  throw Standard_NoSuchObject();

   return gp_Circ2d();
@@ -301,5 +301,5 @@
 gp_Elips2d GEOMUtils::TrsfCurve2d::Ellipse() const
 {
-  Standard_NoSuchObject::Raise();
+  throw Standard_NoSuchObject();

   return gp_Elips2d();
@@ -312,5 +312,5 @@
 gp_Hypr2d GEOMUtils::TrsfCurve2d::Hyperbola() const
 {
-  Standard_NoSuchObject::Raise();
+  throw Standard_NoSuchObject();

   return gp_Hypr2d();
@@ -323,5 +323,5 @@
 gp_Parab2d GEOMUtils::TrsfCurve2d::Parabola() const
 {
-  Standard_NoSuchObject::Raise();
+  throw Standard_NoSuchObject();

   return gp_Parab2d();
@@ -334,5 +334,5 @@
 Standard_Integer GEOMUtils::TrsfCurve2d::Degree() const
 {
-  Standard_NoSuchObject::Raise();
+  throw Standard_NoSuchObject();

   return 0;
@@ -354,5 +354,5 @@
 Standard_Integer GEOMUtils::TrsfCurve2d::NbPoles() const
 {
-  Standard_NoSuchObject::Raise();
+  throw Standard_NoSuchObject();

   return 0;
@@ -365,5 +365,5 @@
 Standard_Integer GEOMUtils::TrsfCurve2d::NbKnots() const
 {
-  Standard_NoSuchObject::Raise();
+  throw Standard_NoSuchObject();

   return 0;
@@ -376,5 +376,5 @@
 Handle(Geom2d_BezierCurve) GEOMUtils::TrsfCurve2d::Bezier() const
 {
-  Standard_NoSuchObject::Raise();
+  throw Standard_NoSuchObject();

   return NULL;
@@ -387,5 +387,5 @@
 Handle(Geom2d_BSplineCurve) GEOMUtils::TrsfCurve2d::BSpline() const
 {
-  Standard_NoSuchObject::Raise();
+  throw Standard_NoSuchObject();

   return NULL;
