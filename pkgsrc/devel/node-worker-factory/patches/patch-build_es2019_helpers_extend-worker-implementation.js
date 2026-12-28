$NetBSD$

Use the native Node module loader and the current exports.
Origin: EmberBSD contributors (AI-assisted).

--- build/es2019/helpers/extend-worker-implementation.js.orig
+++ build/es2019/helpers/extend-worker-implementation.js
@@ -1,6 +1,6 @@
 import { generateUniqueNumber } from 'fast-unique-numbers';
-import { renderUnknownPortIdError } from './error-renderers';
-import { isSupportingTransferables } from './is-supporting-transferables';
+import { renderUnknownPortIdError } from './error-renderers.js';
+import { isSupportingTransferables } from './is-supporting-transferables.js';
 const DESTROY_WORKER_FUNCTIONS = new Map();
 export const extendWorkerImplementation = (createWorker, partialWorkerImplementation, isSupportedFunction) => ({
     ...partialWorkerImplementation,
