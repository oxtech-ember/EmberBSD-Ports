$NetBSD$

Avoid a collision with the system htonll function when it is not a macro.

--- lib/bup/_helpers.c.orig
+++ lib/bup/_helpers.c
@@ -96,7 +96,7 @@
 // This function should technically be macro'd out if it's going to be used
 // more than ocasionally.  As of this writing, it'll actually never be called
 // in real world bup scenarios (because our packs are < MAX_INT bytes).
-static uint64_t htonll(uint64_t value)
+static uint64_t bup_htonll(uint64_t value)
 {
     static const int endian_test = 42;
 
@@ -104,6 +104,8 @@
 	return ((uint64_t)htonl(value & 0xFFFFFFFF) << 32) | htonl(value >> 32);
     return value; // already in network byte order MSB-LSB
 }
+
+#define htonll bup_htonll
 #endif
 
 #define INTEGRAL_ASSIGNMENT_FITS(dest, src) INT_ADD_OK(src, 0, dest)
