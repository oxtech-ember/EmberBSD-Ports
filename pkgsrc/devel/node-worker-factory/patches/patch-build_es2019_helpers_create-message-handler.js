$NetBSD$

Use the native Node module loader and the current exports.
Origin: EmberBSD contributors (AI-assisted).

--- build/es2019/helpers/create-message-handler.js.orig
+++ build/es2019/helpers/create-message-handler.js
@@ -1,4 +1,4 @@
-import { renderMethodNotFoundError, renderMissingResponseError, renderUnexpectedResultError } from './error-renderers';
+import { renderMethodNotFoundError, renderMissingResponseError, renderUnexpectedResultError } from './error-renderers.js';
 export const createMessageHandler = (receiver, workerImplementation) => {
     return async ({ data: { id, method, params } }) => {
         const messageHandler = workerImplementation[method];
