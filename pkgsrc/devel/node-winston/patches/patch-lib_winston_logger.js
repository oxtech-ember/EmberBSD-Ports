$NetBSD$

Use the native Node module loader and the current exports.
Origin: EmberBSD contributors (AI-assisted).

--- lib/winston/logger.js.orig
+++ lib/winston/logger.js
@@ -10,7 +10,7 @@
 const { Stream, Transform } = require('readable-stream');
 const asyncForEach = require('async/forEach');
 const { LEVEL, SPLAT } = require('triple-beam');
-const isStream = require('is-stream');
+const { isStream } = require('is-stream');
 const ExceptionHandler = require('./exception-handler');
 const RejectionHandler = require('./rejection-handler');
 const LegacyTransportStream = require('winston-transport/legacy');
