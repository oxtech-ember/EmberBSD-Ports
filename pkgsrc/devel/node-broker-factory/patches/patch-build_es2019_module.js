$NetBSD$

Use the native Node module loader and the current exports.
Origin: EmberBSD contributors (AI-assisted).

--- build/es2019/module.js.orig
+++ build/es2019/module.js
@@ -1,13 +1,13 @@
 import { generateUniqueNumber } from 'fast-unique-numbers';
-import { createBrokerFactory } from './factories/create-broker';
-import { createCreateOrGetOngoingRequests } from './factories/create-or-get-ongoing-requests';
-import { createExtendBrokerImplementation } from './factories/extend-broker-implementation';
-import { isMessagePort } from './guards/message-port';
+import { createBrokerFactory } from './factories/create-broker.js';
+import { createCreateOrGetOngoingRequests } from './factories/create-or-get-ongoing-requests.js';
+import { createExtendBrokerImplementation } from './factories/extend-broker-implementation.js';
+import { isMessagePort } from './guards/message-port.js';
 /*
  * @todo Explicitly referencing the barrel file seems to be necessary when enabling the
  * isolatedModules compiler option.
  */
-export * from './interfaces/index';
-export * from './types/index';
+export * from './interfaces/index.js';
+export * from './types/index.js';
 export const createBroker = createBrokerFactory(createCreateOrGetOngoingRequests(new WeakMap()), createExtendBrokerImplementation(new WeakMap()), generateUniqueNumber, isMessagePort);
 //# sourceMappingURL=module.js.map