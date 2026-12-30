$NetBSD$

Keep the conversion into std::llround's signed range defined. The public
frequency type is unsigned, while llround returns long long; converting its
rounded upper boundary to double rounds it up to 2^63.

--- Radio.cpp.orig
+++ Radio.cpp
@@ -55,6 +55,6 @@
     if (ok)
       {
-        if (value < 0. || value > static_cast<double>(std::numeric_limits<Frequency>::max ()))
+        if (value < 0. || value >= static_cast<double>(std::numeric_limits<long long>::max ()))
           {
             value = 0.;
             *ok = false;
@@ -93,7 +93,7 @@
     if (ok)
       {
-        if (value < static_cast<double>(std::numeric_limits<Frequency>::min ())
-            || value > static_cast<double>(std::numeric_limits<Frequency>::max ()))
+        if (value < static_cast<double>(std::numeric_limits<long long>::min ())
+            || value >= static_cast<double>(std::numeric_limits<long long>::max ()))
           {
             value = 0.;
             *ok = false;
