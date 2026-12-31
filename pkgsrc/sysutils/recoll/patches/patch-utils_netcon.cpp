$NetBSD$

Include poll.h for single-descriptor waits on kqueue platforms and
fix the duplicate stream operator in the kqueue diagnostic.

--- utils/netcon.cpp.orig
+++ utils/netcon.cpp
@@ -55,8 +55,9 @@
 #include <sys/types.h>
 #include <sys/event.h>
 #include <vector>
-#elif defined(HAVE_POLL)
-// The better select() replacement
+#endif
+#ifdef HAVE_POLL
+// The single-descriptor path uses poll even when the main loop uses kqueue.
 #include <poll.h>
 #include <vector>
 #endif
@@ -362 +363 @@
-                        << it->second->getselevents() << std::dec << " mask, erasing\n");
+                        it->second->getselevents() << std::dec << " mask, erasing\n");
