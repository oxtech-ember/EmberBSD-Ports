$NetBSD$

Use the native Node module loader and the current exports.
Origin: EmberBSD contributors (AI-assisted).

--- build/es2019/interfaces/index.js.orig
+++ build/es2019/interfaces/index.js
@@ -1,5 +1,5 @@
-export * from './broker-actions';
-export * from './broker-definition';
-export * from './default-broker-definition';
-export * from './worker-event';
+export * from './broker-actions.js';
+export * from './broker-definition.js';
+export * from './default-broker-definition.js';
+export * from './worker-event.js';
 //# sourceMappingURL=index.js.map