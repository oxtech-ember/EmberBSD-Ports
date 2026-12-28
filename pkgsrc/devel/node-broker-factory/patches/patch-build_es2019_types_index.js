$NetBSD$

Use the native Node module loader and the current exports.
Origin: EmberBSD contributors (AI-assisted).

--- build/es2019/types/index.js.orig
+++ build/es2019/types/index.js
@@ -1,2 +1,2 @@
-export * from './broker-implementation';
+export * from './broker-implementation.js';
 //# sourceMappingURL=index.js.map