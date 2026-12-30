$NetBSD$

Pass unsigned characters to ctype functions.

--- src/miniwget.c.orig
+++ src/miniwget.c
@@ -267,7 +267,7 @@
 						if(buf[i] == '\r') i++;
 						if(i<n && buf[i] == '\n') i++;
 					}
-					while(i<n && isxdigit(buf[i])
+					while(i<n && isxdigit((unsigned char)buf[i])
 					     && chunksize_buf_index < (sizeof(chunksize_buf)-1))
 					{
 						chunksize_buf[chunksize_buf_index++] = buf[i];
