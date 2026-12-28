$NetBSD$

Use the AbortController and AbortSignal classes built into Node.js.
Origin: EmberBSD contributors (AI-assisted).

--- lib/internal/streams/duplexify.js.orig
+++ lib/internal/streams/duplexify.js
@@ -37,7 +37,7 @@
     : function isBlob(b) {
         return false
       }
-const AbortController = globalThis.AbortController || require('abort-controller').AbortController
+const AbortController = globalThis.AbortController
 const { FunctionPrototypeCall } = require('../../ours/primordials')
 
 // This is needed for pre node 17.
