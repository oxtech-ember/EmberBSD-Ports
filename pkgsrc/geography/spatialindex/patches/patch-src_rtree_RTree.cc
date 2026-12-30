$NetBSD$

Derived from KDOS's nearest-neighbor-data-distance.patch (Kunal Dawn),
https://github.com/kunaldawn/kdos/blob/main/ports/core/gis/libspatialindex/nearest-neighbor-data-distance.patch

Issue 276: preserve custom comparator distance for leaf data, including QGIS
stored-feature geometry and max-distance behavior.

--- src/rtree/RTree.cc.orig
+++ src/rtree/RTree.cc
@@ -613,7 +613,7 @@
                     Data* e = new Data(n->m_pDataLength[cChild], n->m_pData[cChild], *(n->m_ptrMBR[cChild]), n->m_pIdentifier[cChild]);
                     // we need to compare the query with the actual data entry here, so we call the
                     // appropriate getMinimumDistance method of NearestNeighborComparator.
-                    queue.push(NNEntry(n->m_pIdentifier[cChild], e, nnc.getMinimumDistance(query, e->m_region)));
+                    queue.push(NNEntry(n->m_pIdentifier[cChild], e, nnc.getMinimumDistance(query, *e)));
                 }
                 else
                 {
