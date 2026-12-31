$NetBSD$

Qt 6 combines alignment flags with bitwise OR.  Preserve the integer
QVariant expected for Qt::TextAlignmentRole.

--- models/FrequencyList.cpp.orig
+++ models/FrequencyList.cpp
@@ -788,1 +788,1 @@
-              item = Qt::AlignHCenter + Qt::AlignVCenter;
+              item = static_cast<int>(Qt::AlignHCenter | Qt::AlignVCenter);
@@ -946,1 +946,1 @@
-                  item = Qt::AlignLeft + Qt::AlignVCenter;
+                  item = static_cast<int>(Qt::AlignLeft | Qt::AlignVCenter);

