--- src/wayland/meta-xwayland.c.orig
+++ src/wayland/meta-xwayland.c
@@ -602,17 +602,36 @@
 {
   g_autofd int abstract_fd = -1, unix_fd = -1;
 
+#ifdef __linux__
   if (abstract_fd_out)
     {
       abstract_fd = bind_to_abstract_socket (display_index, error);
       if (abstract_fd < 0)
         return FALSE;
     }
+#endif
 
   unix_fd = bind_to_unix_socket (display_index, error);
   if (unix_fd < 0)
     return FALSE;
 
+#ifndef __linux__
+  /* BSD has no abstract Unix sockets.  Xwayland still expects two
+   * listening descriptors, so give it a second reference to the
+   * pathname socket. */
+  if (abstract_fd_out)
+    {
+      abstract_fd = dup (unix_fd);
+      if (abstract_fd < 0)
+        {
+          g_set_error (error, G_IO_ERROR, g_io_error_from_errno (errno),
+                       "Failed to duplicate X11 socket: %s",
+                       g_strerror (errno));
+          return FALSE;
+        }
+    }
+#endif
+
   if (abstract_fd_out)
     *abstract_fd_out = g_steal_fd (&abstract_fd);
   *unix_fd_out = g_steal_fd (&unix_fd);
