$NetBSD$

Use the nanoflann 2 result type internally and keep the PDAL pair API.

--- pdal/private/KDImpl.hpp.orig
+++ pdal/private/KDImpl.hpp
@@ -34,7 +34,7 @@
 
 #pragma once
 
-#include <nanoflann/nanoflann.hpp>
+#include <nanoflann.hpp>
 
 namespace pdal
 {
@@ -99,7 +99,7 @@
         resultSet.init(&output[0], &out_dist_sqr[0]);
 
         std::array<double, 2> pt { x, y };
-        m_index.findNeighbors(resultSet, &pt[0], nanoflann::SearchParams(10));
+        m_index.findNeighbors(resultSet, &pt[0], nanoflann::SearchParameters());
         return output;
     }
 
@@ -112,14 +112,14 @@
         resultSet.init(&indices->front(), &sqr_dists->front());
 
         std::array<double, 2> pt { x, y };
-        m_index.findNeighbors(resultSet, &pt[0], nanoflann::SearchParams(10));
+        m_index.findNeighbors(resultSet, &pt[0], nanoflann::SearchParameters());
     }
 
     PointIdList radius(double x, double y, double r) const
     {
         PointIdList output;
-        std::vector<std::pair<std::size_t, double>> ret_matches;
-        nanoflann::SearchParams params;
+        std::vector<nanoflann::ResultItem<std::size_t, double>> ret_matches;
+        nanoflann::SearchParameters params;
         params.sorted = true;
 
         std::array<double, 2> pt { x, y };
@@ -136,13 +136,18 @@
 
     void radius(double x, double y, double r, RadiusResults& ret_matches) const
     {
-        nanoflann::SearchParams params;
+        nanoflann::SearchParameters params;
 
         std::array<double, 2> pt { x, y };
 
         // Our distance metric is square distance, so we use the square of
         // the radius.
-        m_index.radiusSearch(&pt[0], r * r, ret_matches, params);
+        std::vector<nanoflann::ResultItem<size_t, double>> matches;
+        m_index.radiusSearch(&pt[0], r * r, matches, params);
+        ret_matches.clear();
+        ret_matches.reserve(matches.size());
+        for (const auto& match : matches)
+            ret_matches.emplace_back(match.first, match.second);
     }
 
 private:
@@ -232,7 +237,7 @@
         // neighbor at the given stride.
         nanoflann::KNNResultSet<double, PointId, point_count_t> resultSet(k2);
         resultSet.init(&output[0], &out_dist_sqr[0]);
-        m_index.findNeighbors(resultSet, &pt[0], nanoflann::SearchParams());
+        m_index.findNeighbors(resultSet, &pt[0], nanoflann::SearchParameters());
 
         // Perform the downsampling if a stride is provided.
         if (stride > 1)
@@ -256,14 +261,14 @@
         pt.push_back(x);
         pt.push_back(y);
         pt.push_back(z);
-        m_index.findNeighbors(resultSet, &pt[0], nanoflann::SearchParams(10));
+        m_index.findNeighbors(resultSet, &pt[0], nanoflann::SearchParameters());
     }
 
     PointIdList radius(double x, double y, double z, double r) const
     {
         PointIdList output;
-        std::vector<std::pair<std::size_t, double>> ret_matches;
-        nanoflann::SearchParams params;
+        std::vector<nanoflann::ResultItem<std::size_t, double>> ret_matches;
+        nanoflann::SearchParameters params;
         params.sorted = true;
 
         std::vector<double> pt { x, y, z };
@@ -280,13 +285,18 @@
 
     void radius(double x, double y, double z, double r, RadiusResults& ret_matches) const
     {
-        nanoflann::SearchParams params;
+        nanoflann::SearchParameters params;
 
         std::vector<double> pt { x, y, z };
 
         // Our distance metric is square distance, so we use the square of
         // the radius.
-        m_index.radiusSearch(&pt[0], r * r, ret_matches, params);
+        std::vector<nanoflann::ResultItem<size_t, double>> matches;
+        m_index.radiusSearch(&pt[0], r * r, matches, params);
+        ret_matches.clear();
+        ret_matches.reserve(matches.size());
+        for (const auto& match : matches)
+            ret_matches.emplace_back(match.first, match.second);
     }
 
 private:
@@ -341,7 +351,7 @@
         // neighbor at the given stride.
         nanoflann::KNNResultSet<double, PointId, point_count_t> resultSet(k2);
         resultSet.init(&output[0], &out_dist_sqr[0]);
-        m_index.findNeighbors(resultSet, &pt[0], nanoflann::SearchParams());
+        m_index.findNeighbors(resultSet, &pt[0], nanoflann::SearchParameters());
 
         // Perform the downsampling if a stride is provided.
         if (stride > 1)
@@ -356,8 +366,8 @@
     PointIdList radius(PointId idx, double r) const
     {
         PointIdList output;
-        std::vector<std::pair<std::size_t, double>> ret_matches;
-        nanoflann::SearchParams params;
+        std::vector<nanoflann::ResultItem<std::size_t, double>> ret_matches;
+        nanoflann::SearchParameters params;
         params.sorted = true;
 
         std::vector<double> pt;
