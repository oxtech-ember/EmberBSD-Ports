$NetBSD$

Origin: EmberBSD (AI-assisted). Not sent upstream.

The dimension test writes a 33-byte PNG header to a 33-byte fmemopen()
stream. NetBSD fmemopen() keeps the last byte for NUL, so the flush fails.
POSIX.1-2024 lets the write use that byte. The cleanup code then calls
finish_output() again. It reports the same error and jumps back with no
limit, so the test does not end.

Give the stream one spare byte. Let a cleanup error return one time.
Only the test program changes. It is not installed.

--- src/bmpsizetest.c.orig
+++ src/bmpsizetest.c
@@ -435,7 +435,8 @@
   struct my_error_mgr myerr;
   struct jpeg_error_mgr *jerr = &myerr.pub;
   djpeg_dest_ptr dest_mgr = NULL;
-  unsigned char ph[33];
+  /* One spare byte: NetBSD fmemopen() keeps the last byte for NUL. */
+  unsigned char ph[34];
   int retval = 0;
   FILE *file = NULL;
 
@@ -473,7 +474,7 @@
     retval = -1;
     goto bailout;
   }
-  if ((file = fmemopen((void *)&ph, 33, "w")) == NULL)
+  if ((file = fmemopen((void *)&ph, sizeof(ph), "w")) == NULL)
     THROW("Can't open file", strerror(errno));
 
   if (setjmp(myerr.setjmp_buffer)) {
@@ -485,8 +486,13 @@
   (*dest_mgr->start_output) (&cinfo, dest_mgr);
 
 bailout:
-  if (dest_mgr)
-    (*dest_mgr->finish_output) (&cinfo, dest_mgr);
+  if (dest_mgr) {
+    /* A flush error must leave cleanup instead of retrying it forever. */
+    if (setjmp(myerr.setjmp_buffer))
+      retval = -1;
+    else
+      (*dest_mgr->finish_output) (&cinfo, dest_mgr);
+  }
   jpeg_destroy_decompress(&cinfo);
   if (file) fclose(file);
   return retval;
