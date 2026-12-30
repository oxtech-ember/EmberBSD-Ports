$NetBSD$

--- src/tl/tl/tlGit.cc.orig
+++ src/tl/tl/tlGit.cc
@@ -125,7 +125,7 @@
   return 0;
 }
 
-static void
+static int
 checkout_progress(const char * /*path*/, size_t cur, size_t tot, void *payload)
 {
   tl::RelativeProgress *progress = reinterpret_cast<tl::RelativeProgress *> (payload);
@@ -137,6 +137,8 @@
   } catch (...) {
     //  ignore cancel requests (TODO: how to stop?)
   }
+
+  return 0;
 }
 
 static void check (int error)

