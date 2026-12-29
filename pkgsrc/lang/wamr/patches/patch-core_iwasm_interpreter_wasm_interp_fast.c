$NetBSD$

Avoid conflicts with the NetBSD popcount declarations in strings.h.

--- core/iwasm/interpreter/wasm_interp_fast.c.orig
+++ core/iwasm/interpreter/wasm_interp_fast.c
@@ -235,7 +235,7 @@
 }
 
 static inline uint32
-popcount32(uint32 u)
+wamr_popcount32(uint32 u)
 {
     uint32 ret = 0;
     while (u) {
@@ -246,7 +246,7 @@
 }
 
 static inline uint32
-popcount64(uint64 u)
+wamr_popcount64(uint64 u)
 {
     uint32 ret = 0;
     while (u) {
@@ -4261,7 +4261,7 @@
 
             HANDLE_OP(WASM_OP_I32_POPCNT)
             {
-                DEF_OP_BIT_COUNT(uint32, I32, popcount32);
+                DEF_OP_BIT_COUNT(uint32, I32, wamr_popcount32);
                 HANDLE_OP_END();
             }
 
@@ -4431,7 +4431,7 @@
 
             HANDLE_OP(WASM_OP_I64_POPCNT)
             {
-                DEF_OP_BIT_COUNT(uint64, I64, popcount64);
+                DEF_OP_BIT_COUNT(uint64, I64, wamr_popcount64);
                 HANDLE_OP_END();
             }
 
