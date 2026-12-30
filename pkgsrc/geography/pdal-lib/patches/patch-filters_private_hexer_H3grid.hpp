$NetBSD$

Use the installed header and public symbols of the shared dependency.

--- filters/private/hexer/H3grid.hpp.orig
+++ filters/private/hexer/H3grid.hpp
@@ -5,7 +5,7 @@
 #undef max
 #endif // WINDOWS
 
-#include <h3api.h>
+#include <h3/h3api.h>
 
 #include "BaseGrid.hpp"
 
@@ -29,7 +29,7 @@
 
     H3Index ij2h3(HexId ij)
         {   H3Index h3;
-            if (PDALH3localIjToCell(m_origin, &ij, 0, &h3) != E_SUCCESS) {
+            if (localIjToCell(m_origin, &ij, 0, &h3) != E_SUCCESS) {
                 std::ostringstream oss;
                 oss << "Can't convert IJ (" << ij.i <<
                     ", " << ij.j <<") to H3Index.";
@@ -40,7 +40,7 @@
     // Convert H3 index to IJ coordinates
     HexId h32ij(H3Index h3)
         {   HexId ij;
-            if (PDALH3cellToLocalIj(m_origin, h3, 0, &ij) != E_SUCCESS) {
+            if (cellToLocalIj(m_origin, h3, 0, &ij) != E_SUCCESS) {
                 std::ostringstream oss;
                 oss << "Can't convert H3 index " << h3 <<
                     " to IJ.";
@@ -52,7 +52,7 @@
 
     void addXY(double& x, double& y)
         {
-          Point p{PDALH3degsToRads(x), PDALH3degsToRads(y)};
+          Point p{degsToRads(x), degsToRads(y)};
           addPoint(p);
         }
     double height()
