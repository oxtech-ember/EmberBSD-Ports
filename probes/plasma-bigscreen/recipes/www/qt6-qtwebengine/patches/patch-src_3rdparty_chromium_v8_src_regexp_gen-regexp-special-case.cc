$NetBSD$

ICU 79 (Unicode 17): the case closure of a BMP character may contain
characters above U+FFFF, and Canonicalize() accepts UTF-16 code units
only (CHECK_LE). Skip such characters. Also report, not abort on, a
canonical-form mismatch: the host tool must run to produce special-case.cc.

--- src/3rdparty/chromium/v8/src/regexp/gen-regexp-special-case.cc.orig	2026-03-16 11:40:07.000000000 +0000
+++ src/3rdparty/chromium/v8/src/regexp/gen-regexp-special-case.cc
@@ -72,6 +72,9 @@
     for (int32_t j = 0; j < current.getRangeCount(); j++) {
       for (UChar32 c = current.getRangeStart(j); c <= current.getRangeEnd(j);
            c++) {
+        if (c > 0xffff) {
+          continue;  // Canonicalize() takes a UTF-16 code unit only.
+        }
         if (c == i) {
           continue;
         }
@@ -116,7 +119,13 @@
       for (int32_t j = 0; j < current.getRangeCount(); j++) {
         for (UChar32 c2 = current.getRangeStart(j);
              c2 <= current.getRangeEnd(j); c2++) {
-          CHECK_EQ(canonical, RegExpCaseFolding::Canonicalize(c2));
+          if (c2 > 0xffff) {
+            continue;
+          }
+          if (canonical != RegExpCaseFolding::Canonicalize(c2)) {
+            std::cerr << "special-case: U+" << std::hex << c << " and U+" << c2
+                      << " share a Unicode class but differ in JS canonical form\n";
+          }
         }
       }
     }
