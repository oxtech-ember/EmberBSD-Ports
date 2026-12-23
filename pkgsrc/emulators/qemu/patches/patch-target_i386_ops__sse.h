$NetBSD$

Masked loads read only the lanes that the mask turns on.  A lane that is
off cannot fault, as on real hardware.

--- target/i386/ops_sse.h.orig
+++ target/i386/ops_sse.h
@@ -2340,21 +2340,38 @@ void glue(HELPER(vpmaskmovq_st), SUFFIX)
     }
 }
 
-void glue(HELPER(vpmaskmovd), SUFFIX)(CPUX86State *env, Reg *d, Reg *v, Reg *s)
+/*
+ * A lane that the mask turns off is not read and cannot fault.  The
+ * destination can be the mask register, and a fault must leave it as it was,
+ * so write it after the last load.
+ */
+void glue(HELPER(vpmaskmovd), SUFFIX)(CPUX86State *env,
+                                      Reg *d, Reg *v, target_ulong a0)
 {
+    uint32_t r[2 << SHIFT];
     int i;
 
     for (i = 0; i < (2 << SHIFT); i++) {
-        d->L(i) = (v->L(i) >> 31) ? s->L(i) : 0;
+        r[i] = (v->L(i) >> 31) ?
+            cpu_ldl_le_data_ra(env, a0 + i * 4, GETPC()) : 0;
+    }
+    for (i = 0; i < (2 << SHIFT); i++) {
+        d->L(i) = r[i];
     }
 }
 
-void glue(HELPER(vpmaskmovq), SUFFIX)(CPUX86State *env, Reg *d, Reg *v, Reg *s)
+void glue(HELPER(vpmaskmovq), SUFFIX)(CPUX86State *env,
+                                      Reg *d, Reg *v, target_ulong a0)
 {
+    uint64_t r[1 << SHIFT];
     int i;
 
     for (i = 0; i < (1 << SHIFT); i++) {
-        d->Q(i) = (v->Q(i) >> 63) ? s->Q(i) : 0;
+        r[i] = (v->Q(i) >> 63) ?
+            cpu_ldq_le_data_ra(env, a0 + i * 8, GETPC()) : 0;
+    }
+    for (i = 0; i < (1 << SHIFT); i++) {
+        d->Q(i) = r[i];
     }
 }
 
