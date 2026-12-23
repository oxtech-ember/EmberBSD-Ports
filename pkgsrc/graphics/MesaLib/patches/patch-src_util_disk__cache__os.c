$NetBSD$

Origin: EmberBSD; AI-assisted NetBSD portability repair. Not submitted upstream.
posix_fallocate() returns ENOTSUP on NetBSD file systems without it (FFS),
not EOPNOTSUPP. The shader cache index was not created, so the disk cache
stayed off and wrote nothing. Use ftruncate() for both values.

--- src/util/disk_cache_os.c.orig
+++ src/util/disk_cache_os.c
@@ -1205,7 +1205,7 @@
        */
       int ret = posix_fallocate(fd, 0, size);
       if (ret != 0) {
-         if (ret == EOPNOTSUPP) {
+         if (ret == EOPNOTSUPP || ret == ENOTSUP) {
             if (ftruncate(fd, size) == -1)
                goto path_fail;
          } else {
