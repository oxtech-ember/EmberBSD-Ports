$NetBSD$

Use explicit Qt 6 types, widget headers and contiguous storage.

--- src/loader.cpp.orig
+++ src/loader.cpp
@@ -61,5 +61,5 @@
 
     // Sort the set of vertices (to deduplicate)
-    parallel_sort(verts.begin(), verts.end(), threads);
+    parallel_sort(verts.data(), verts.data() + verts.size(), threads);
 
     // This vector will store triangles as sets of 3 indices
