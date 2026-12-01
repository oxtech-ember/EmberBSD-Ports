$NetBSD: patch-hw_9pfs_9p.c,v 1.2 2026/01/05 10:11:38 adam Exp $

Add BSD support for fsdev 9p.

--- hw/9pfs/9p.c.orig	2026-11-30 18:05:44.000000000 +0000
+++ hw/9pfs/9p.c
@@ -138,7 +138,7 @@ static int dotl_to_open_flags(int flags)
         { P9_DOTL_NONBLOCK, O_NONBLOCK } ,
         { P9_DOTL_DSYNC, O_DSYNC },
         { P9_DOTL_FASYNC, FASYNC },
-#if !defined(CONFIG_DARWIN) && !defined(CONFIG_FREEBSD)
+#if !defined(CONFIG_DARWIN) && !defined(CONFIG_FREEBSD) && defined(O_NOATIME)
         { P9_DOTL_NOATIME, O_NOATIME },
 #endif
 #ifndef CONFIG_DARWIN
@@ -2451,7 +2451,15 @@ static int coroutine_fn v9fs_do_readdir_
         if (err || !dent) {
             break;
         }
+#if !defined(CONFIG_LINUX) && !defined(CONFIG_DARWIN)
+        current_dir_pos = v9fs_co_telldir(pdu, fidp);
+        if (current_dir_pos < 0) {
+            err = current_dir_pos;
+            break;
+        }
+#else
         current_dir_pos = qemu_dirent_off(dent);
+#endif
         err = v9fs_co_name_to_path(pdu, &fidp->path, dent->d_name, &path);
         if (err < 0) {
             break;
@@ -2690,7 +2698,11 @@ static int coroutine_fn v9fs_do_readdir(
             qid.version = 0;
         }
 
+#if !defined(CONFIG_LINUX) && !defined(CONFIG_DARWIN)
+        off = e->dirent_off;
+#else
         off = qemu_dirent_off(dent);
+#endif
         v9fs_string_init(&name);
         v9fs_string_sprintf(&name, "%s", dent->d_name);
 
@@ -3763,7 +3775,11 @@ v9fs_fill_statfs(V9fsState *s, V9fsPDU *
     if (!bsize_factor) {
         bsize_factor = 1;
     }
+#ifdef __NetBSD__
+    f_type  = 0;                /* XXX struct statvfs::f_type? (fstypename?) */
+#else
     f_type  = stbuf->f_type;
+#endif
     f_bsize = stbuf->f_bsize;
     f_bsize *= bsize_factor;
     /*
@@ -3780,10 +3796,14 @@ v9fs_fill_statfs(V9fsState *s, V9fsPDU *
     fsid_val = (unsigned int)stbuf->f_fsid.val[0] |
                (unsigned long long)stbuf->f_fsid.val[1] << 32;
     f_namelen = NAME_MAX;
-#else
+#elif defined CONFIG_LINUX
     fsid_val = (unsigned int) stbuf->f_fsid.__val[0] |
                (unsigned long long)stbuf->f_fsid.__val[1] << 32;
     f_namelen = stbuf->f_namelen;
+#elif defined __NetBSD__
+    fsid_val = (unsigned int) stbuf->f_fsidx.__fsid_val[0] |
+               (unsigned long long)stbuf->f_fsidx.__fsid_val[1] << 32;
+    f_namelen = NAME_MAX;
 #endif
 
     return pdu_marshal(pdu, offset, "ddqqqqqqd",
@@ -4170,7 +4190,7 @@ out_nofid:
     v9fs_string_free(&name);
 }
 
-#if defined(CONFIG_LINUX)
+#if defined(CONFIG_LINUX) || defined(__NetBSD__)
 /* Currently, only Linux has XATTR_SIZE_MAX */
 #define P9_XATTR_SIZE_MAX XATTR_SIZE_MAX
 #elif defined(CONFIG_DARWIN)
