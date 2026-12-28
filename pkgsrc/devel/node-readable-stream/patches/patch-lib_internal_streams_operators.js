$NetBSD$

Use the AbortController and AbortSignal classes built into Node.js.
Origin: EmberBSD contributors (AI-assisted).

--- lib/internal/streams/operators.js.orig
+++ lib/internal/streams/operators.js
@@ -1,6 +1,6 @@
 'use strict'
 
-const AbortController = globalThis.AbortController || require('abort-controller').AbortController
+const AbortController = globalThis.AbortController
 const {
   codes: { ERR_INVALID_ARG_VALUE, ERR_INVALID_ARG_TYPE, ERR_MISSING_ARGS, ERR_OUT_OF_RANGE },
   AbortError
