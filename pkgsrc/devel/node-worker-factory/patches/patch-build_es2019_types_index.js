$NetBSD$

Use the native Node module loader and the current exports.
Origin: EmberBSD contributors (AI-assisted).

--- build/es2019/types/index.js.orig
+++ build/es2019/types/index.js
@@ -1,12 +1,12 @@
-export * from './destroy-worker-function';
-export * from './message';
-export * from './message-receiver';
-export * from './message-receiver-with-params';
-export * from './message-receiver-without-params';
-export * from './typed-array';
-export * from './value';
-export * from './value-map';
-export * from './worker-definition';
-export * from './worker-implementation';
-export * from './worker-message';
+export * from './destroy-worker-function.js';
+export * from './message.js';
+export * from './message-receiver.js';
+export * from './message-receiver-with-params.js';
+export * from './message-receiver-without-params.js';
+export * from './typed-array.js';
+export * from './value.js';
+export * from './value-map.js';
+export * from './worker-definition.js';
+export * from './worker-implementation.js';
+export * from './worker-message.js';
 //# sourceMappingURL=index.js.map