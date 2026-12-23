$NetBSD$

Declare free in the WASI C++ translation unit.

--- extensions/spellcheck/hunspell/glue/mozHunspellRLBoxSandbox.cpp.orig
+++ extensions/spellcheck/hunspell/glue/mozHunspellRLBoxSandbox.cpp
@@ -4,6 +4,8 @@
 
 #include "mozHunspellRLBoxSandbox.h"
 #include "mozHunspellRLBoxGlue.h"
+
+#include <cstdlib>
 
 FileMgr::FileMgr(const char* aFilename, const char* aKey) : mFd(0) {
   // The key is not used in firefox
@@ -15,7 +17,7 @@
   bool ok = moz_glue_hunspell_get_line(mFd, &line);
   if (ok && line) {
     aResult = line;
-    free(line);
+    std::free(line);
   }
   return ok;
 }
