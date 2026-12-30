$NetBSD$

Use the installed header and public symbols of the shared dependency.

--- filters/private/hexer/H3grid.cpp.orig
+++ filters/private/hexer/H3grid.cpp
@@ -1,7 +1,7 @@
 #include <assert.h>
 #include <sstream>
 
-#include <h3api.h>
+#include <h3/h3api.h>
 
 #include "BaseGrid.hpp"
 #include "H3grid.hpp"
@@ -37,7 +37,7 @@
 {
     H3Index index(0);
     LatLng ll{p.m_y, p.m_x};
-    if (PDALH3latLngToCell(&ll, m_res, &index) != E_SUCCESS) {
+    if (latLngToCell(&ll, m_res, &index) != E_SUCCESS) {
             std::ostringstream oss;
             oss << "Can't convert LatLng (" << ll.lat <<
                 ", " << ll.lng <<") to H3Index.";
@@ -53,7 +53,7 @@
 Point H3Grid::findPoint(Segment& s)
 {
     DirEdge dir_edge;
-    if (PDALH3cellsToDirectedEdge(ij2h3(s.hex), ij2h3(edgeHex(s.hex, s.edge)), &dir_edge) != E_SUCCESS) {
+    if (cellsToDirectedEdge(ij2h3(s.hex), ij2h3(edgeHex(s.hex, s.edge)), &dir_edge) != E_SUCCESS) {
         std::ostringstream oss;
         oss << "Can't get directed edge between hexagons (" << s.hex.i <<
             ", " << s.hex.j <<") and (" << edgeHex(s.hex, s.edge).i <<", " <<
@@ -63,10 +63,10 @@
 
     CellBoundary edge_bound;
 
-    if (PDALH3directedEdgeToBoundary(dir_edge, &edge_bound) != E_SUCCESS)
+    if (directedEdgeToBoundary(dir_edge, &edge_bound) != E_SUCCESS)
         throw hexer_error("unable to get cell boundary from directed edge!");
-    double x = PDALH3radsToDegs(edge_bound.verts[1].lng);
-    double y = PDALH3radsToDegs(edge_bound.verts[1].lat);
+    double x = radsToDegs(edge_bound.verts[1].lng);
+    double y = radsToDegs(edge_bound.verts[1].lat);
 
     return Point{x, y};
 }
