$NetBSD$

Use the AbortController and AbortSignal classes built into Node.js.
Origin: EmberBSD contributors (AI-assisted).

--- lib/ours/util.js.orig
+++ lib/ours/util.js
@@ -6,8 +6,8 @@
   codes: { ERR_INVALID_ARG_TYPE }
 } = require('./errors')
 const { kResistStopPropagation, AggregateError, SymbolDispose } = require('./primordials')
-const AbortSignal = globalThis.AbortSignal || require('abort-controller').AbortSignal
-const AbortController = globalThis.AbortController || require('abort-controller').AbortController
+const AbortSignal = globalThis.AbortSignal
+const AbortController = globalThis.AbortController
 const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor
 const Blob = globalThis.Blob || bufferModule.Blob
 /* eslint-disable indent */
