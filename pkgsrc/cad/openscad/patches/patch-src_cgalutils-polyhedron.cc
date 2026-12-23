$NetBSD$

Traverse the CGAL 6 polyhedron with public iterators. Keep OpenSCAD face winding.
Origin: EmberBSD (AI-assisted).

--- src/cgalutils-polyhedron.cc.orig
+++ src/cgalutils-polyhedron.cc
@@ -344,5 +344,23 @@

     Polyhedron_writer writer;
-    generic_print_polyhedron(sstream, p, writer);
+    writer.write_header(sstream, p.size_of_vertices(), p.size_of_halfedges(), p.size_of_facets());
+    for (auto v = p.vertices_begin(); v != p.vertices_end(); ++v) {
+      const auto &point = v->point();
+      writer.write_vertex(CGAL::to_double(point.x()), CGAL::to_double(point.y()),
+                          CGAL::to_double(point.z()));
+    }
+    CGAL::Inverse_index<typename Polyhedron::Vertex_const_iterator> index(
+        p.vertices_begin(), p.vertices_end());
+    writer.write_facet_header();
+    for (auto face = p.facets_begin(); face != p.facets_end(); ++face) {
+      auto edge = face->facet_begin();
+      const auto first = edge;
+      writer.write_facet_begin(face->facet_degree());
+      do {
+        writer.write_facet_vertex_index(index[edge->vertex()]);
+      } while (++edge != first);
+      writer.write_facet_end();
+    }
+    writer.write_footer();
 		
 		return sstream.str();
