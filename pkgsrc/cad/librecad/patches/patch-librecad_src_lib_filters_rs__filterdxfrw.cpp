--- librecad/src/lib/filters/rs_filterdxfrw.cpp.orig
+++ librecad/src/lib/filters/rs_filterdxfrw.cpp
@@ -3879,11 +3879,11 @@
                    ) {
                     //found tag, append parsed part
                     res.append(data.mid(j,i-j));
-                    int pos = data.indexOf(0x7D, i+3);//find '}'
+                    int pos = data.indexOf(QChar(0x7D), i+3);//find '}'
                     if (pos <0) break; //'}' not found
                     QString tmp = data.mid(i+1, pos-i-1);
                     do {
-                        tmp = tmp.remove(0,tmp.indexOf(0x3B, 0)+1 );//remove to ';'
+                        tmp = tmp.remove(0,tmp.indexOf(QChar(0x3B), 0)+1 );//remove to ';'
                     } while(tmp.startsWith("\\f") || tmp.startsWith("\\H") || tmp.startsWith("\\C"));
                     res.append(tmp);
                     i = j = pos;
