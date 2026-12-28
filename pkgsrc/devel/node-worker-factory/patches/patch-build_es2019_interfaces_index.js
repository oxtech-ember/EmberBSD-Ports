$NetBSD$

Use the native Node module loader and the current exports.
Origin: EmberBSD contributors (AI-assisted).

--- build/es2019/interfaces/index.js.orig
+++ build/es2019/interfaces/index.js
@@ -1,15 +1,15 @@
-export * from './broker-event';
-export * from './broker-message';
-export * from './default-worker-definition';
-export * from './error';
-export * from './error-notification';
-export * from './error-response';
-export * from './notification';
-export * from './receiver';
-export * from './request';
-export * from './value-array';
-export * from './value-map';
-export * from './worker-definition';
-export * from './worker-error-message';
-export * from './worker-result-message';
+export * from './broker-event.js';
+export * from './broker-message.js';
+export * from './default-worker-definition.js';
+export * from './error.js';
+export * from './error-notification.js';
+export * from './error-response.js';
+export * from './notification.js';
+export * from './receiver.js';
+export * from './request.js';
+export * from './value-array.js';
+export * from './value-map.js';
+export * from './worker-definition.js';
+export * from './worker-error-message.js';
+export * from './worker-result-message.js';
 //# sourceMappingURL=index.js.map