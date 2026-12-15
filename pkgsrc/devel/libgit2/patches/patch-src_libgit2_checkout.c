$NetBSD$

Protect sequential checkout removal from detected parent symlinks.

--- src/libgit2/checkout.c.orig
+++ src/libgit2/checkout.c
@@ -1940,7 +1940,8 @@
 	const char *str;
 	size_t i;
 	uint32_t flg = GIT_RMDIR_EMPTY_PARENTS |
-		GIT_RMDIR_REMOVE_FILES | GIT_RMDIR_REMOVE_BLOCKERS;
+		GIT_RMDIR_REMOVE_FILES | GIT_RMDIR_REMOVE_BLOCKERS |
+		GIT_RMDIR_CHECK_PARENTS;
 
 	if (data->opts.checkout_strategy & GIT_CHECKOUT_SKIP_LOCKED_DIRECTORIES)
 		flg |= GIT_RMDIR_SKIP_NONEMPTY;
