$NetBSD: patch-qemu-options.hx,v 1.7 2024/07/10 06:52:48 triaxx Exp $

Document the configured pkgsrc paths for the default TAP scripts.

--- qemu-options.hx.orig
+++ qemu-options.hx
@@ -3559,9 +3559,8 @@
     Use the network script file to configure it and the network script
     dfile to deconfigure it. If name is not provided, the OS
     automatically provides one. The default network configure script is
-    ``<sysconfdir>/qemu-ifup`` and the default network deconfigure script is
-    ``<sysconfdir>/qemu-ifdown``, where ``<sysconfdir>`` is the system
-    configuration directory at build time (typically ``/etc``).
+    ``@PKG_SYSCONFDIR@/qemu-ifup`` and the default network deconfigure script is
+    ``@PKG_SYSCONFDIR@/qemu-ifdown``.
     Use ``[down]script=`` to disable script execution.
     Using ``[down]script=no`` is deprecated; it disables script
     execution now, but in a future version it will be treated as a
