$NetBSD$

Use the AbortController and AbortSignal classes built into Node.js.
Origin: EmberBSD contributors (AI-assisted).

--- lib/internal/streams/pipeline.js.orig
+++ lib/internal/streams/pipeline.js
@@ -34,7 +34,7 @@
   isReadableStream,
   isReadableFinished
 } = require('./utils')
-const AbortController = globalThis.AbortController || require('abort-controller').AbortController
+const AbortController = globalThis.AbortController
 let PassThrough
 let Readable
 let addAbortListener
