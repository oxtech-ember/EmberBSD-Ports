$NetBSD$

Use the native Node module loader and the current exports.
Origin: EmberBSD contributors (AI-assisted).

--- build/es2019/module.js.orig
+++ build/es2019/module.js
@@ -1,12 +1,12 @@
-import { createMessageHandler } from './helpers/create-message-handler';
-import { extendWorkerImplementation } from './helpers/extend-worker-implementation';
-import { isSupportingTransferables } from './helpers/is-supporting-transferables';
+import { createMessageHandler } from './helpers/create-message-handler.js';
+import { extendWorkerImplementation } from './helpers/extend-worker-implementation.js';
+import { isSupportingTransferables } from './helpers/is-supporting-transferables.js';
 /*
  * @todo Explicitly referencing the barrel file seems to be necessary when enabling the
  * isolatedModules compiler option.
  */
-export * from './interfaces/index';
-export * from './types/index';
+export * from './interfaces/index.js';
+export * from './types/index.js';
 export const createWorker = (receiver, workerImplementation, isSupportedFunction = () => true) => {
     const fullWorkerImplementation = extendWorkerImplementation(createWorker, workerImplementation, isSupportedFunction);
     const messageHandler = createMessageHandler(receiver, fullWorkerImplementation);
