$NetBSD$

Use the current MCAP read-bound API.

--- rosbag2_storage_mcap/src/mcap_storage.cpp.orig
+++ rosbag2_storage_mcap/src/mcap_storage.cpp
@@ -636,14 +636,14 @@
   ensure_summary_read();
   mcap::ReadMessageOptions options;
   if (read_order_ == mcap::ReadMessageOptions::ReadOrder::ReverseLogTimeOrder) {
-    options.startTime = 0;
+    options.startingAt(0);
     // endTime is an exclusive range endpoint, but we want to start from `last_read_time_point_`.
     // therefore, the time range we pass to the MCAP library is one nanosecond later than the
     // seek point specified.
-    options.endTime = mcap::Timestamp(last_read_time_point_ + 1);
+    options.endingBefore(mcap::Timestamp(last_read_time_point_ + 1));
   } else {
-    options.startTime = mcap::Timestamp(last_read_time_point_);
-    options.endTime = mcap::MaxTime;
+    options.startingAt(mcap::Timestamp(last_read_time_point_));
+    options.endingBefore(mcap::MaxTime);
   }
   options.readOrder = read_order_;
 
