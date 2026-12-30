--- librecad/src/lib/filters/rs_filterdxf.cpp.orig
+++ librecad/src/lib/filters/rs_filterdxf.cpp
@@ -2380,7 +2380,7 @@
 
     while (true) {
         tmp = tmp/c;
-        blkName.append((char) tmp %10 + 48);
+        blkName.append(QChar('0' + (tmp % 10)));
         c *= 10;
         if (tmp < 10) {
             break;
--- librecad/src/lib/filters/rs_filterdxfrw.cpp.orig
+++ librecad/src/lib/filters/rs_filterdxfrw.cpp
@@ -3108,7 +3108,7 @@
 
     while (true) {
         tmp = tmp/c;
-        blkName.append((char) tmp %10 + 48);
+        blkName.append(QChar('0' + (tmp % 10)));
         c *= 10;
         if (tmp < 10) {
             break;
--- librecad/src/lib/filters/rs_filterjww.cpp.orig
+++ librecad/src/lib/filters/rs_filterjww.cpp
@@ -2381,7 +2381,7 @@
 
         while (true) {
                 tmp = tmp/c;
-                blkName.append((char) tmp %10 + 48);
+                blkName.append(QChar('0' + (tmp % 10)));
                 c *= 10;
                 if (tmp < 10) {
                         break;
