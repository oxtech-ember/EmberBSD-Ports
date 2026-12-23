$NetBSD$

Use the public CGAL 6 projection traits with the selected kernel.
Origin: EmberBSD (AI-assisted).

--- src/cgalutils-tess.cc.orig
+++ src/cgalutils-tess.cc
@@ -7,9 +7,5 @@
 #undef NDEBUG
 #include <CGAL/Constrained_Delaunay_triangulation_2.h>
-#if CGAL_VERSION_NR >= CGAL_VERSION_NUMBER(4,11,0)
-  #include <CGAL/Triangulation_2_projection_traits_3.h>
-#else
-  #include <CGAL/Triangulation_2_filtered_projection_traits_3.h>
-#endif
+#include <CGAL/Projection_traits_3.h>
 #include <CGAL/Triangulation_face_base_with_info_2.h>
 #pragma pop_macro("NDEBUG")
@@ -20,5 +16,5 @@
 };

-typedef CGAL::Triangulation_2_filtered_projection_traits_3<K> Projection;
+typedef CGAL::Projection_traits_3<K> Projection;
 typedef CGAL::Triangulation_face_base_with_info_2<FaceInfo, K> Fbb;
 typedef CGAL::Triangulation_data_structure_2<
