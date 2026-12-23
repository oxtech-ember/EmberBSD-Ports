$NetBSD$

Add the operand size of the scalar FMA instructions.

--- target/i386/tcg/decode-new.h.orig
+++ target/i386/tcg/decode-new.h
@@ -90,6 +90,7 @@ typedef enum X86OpSize {
     X86_SIZE_d64,
     X86_SIZE_f64,
     X86_SIZE_xh, /* SSE/AVX packed half register */
+    X86_SIZE_ssd, /* SSE/AVX scalar, single or double precision by VEX.W */
 } X86OpSize;
 
 typedef enum X86CPUIDFeature {
