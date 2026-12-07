$NetBSD$

Supply missing CJS wrapper arguments in the NetBSD renderer.

--- src/preload/index.ts.orig
+++ src/preload/index.ts
@@ -1,5 +1,20 @@
 import type { RemoteRpcApi } from '../main/index.ts';
 
+// Electron 45.4.1nb2 omits the three extra CJS wrapper arguments on NetBSD.
+if (typeof process === 'undefined') {
+  const rendererProcess = require('node:process') as typeof process;
+  if (rendererProcess.platform === 'netbsd' && rendererProcess.type === 'renderer'
+      && rendererProcess.isMainFrame && globalThis.process === rendererProcess && typeof globalThis.Buffer === 'function') {
+    const { wrapper } = require('node:module') as { wrapper: [string, string] };
+    const original = wrapper[0];
+    const corrected = original.replace(
+      '__dirname, process, global, Buffer) {',
+      '__dirname, process = globalThis.process, global = globalThis, Buffer = globalThis.Buffer) {',
+    );
+    if (corrected !== original) wrapper[0] = corrected;
+  }
+}
+
 // eslint-disable-next-line @typescript-eslint/no-require-imports
 const { ipcRenderer } = require('electron');
 
