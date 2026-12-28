$NetBSD$

Use the native Node module loader and the current exports.
Origin: EmberBSD contributors (AI-assisted).

--- build/es2019/module.js.orig
+++ build/es2019/module.js
@@ -1,13 +1,13 @@
 import { createWorker } from 'worker-factory';
-import { createClearTimer } from './factories/clear-timer';
-import { createSetTimeoutCallback } from './factories/set-timeout-callback';
-import { createSetTimer } from './factories/set-timer';
+import { createClearTimer } from './factories/clear-timer.js';
+import { createSetTimeoutCallback } from './factories/set-timeout-callback.js';
+import { createSetTimer } from './factories/set-timer.js';
 /*
  * @todo Explicitly referencing the barrel file seems to be necessary when enabling the
  * isolatedModules compiler option.
  */
-export * from './interfaces/index';
-export * from './types/index';
+export * from './interfaces/index.js';
+export * from './types/index.js';
 const intervalIdentifiersAndResolvers = new Map();
 const clearInterval = createClearTimer(globalThis.clearTimeout, intervalIdentifiersAndResolvers);
 const timeoutIdentifiersAndResolvers = new Map();
