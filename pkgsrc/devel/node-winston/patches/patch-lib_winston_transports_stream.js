$NetBSD$

Use the native Node module loader and the current exports.
Origin: EmberBSD contributors (AI-assisted).

--- lib/winston/transports/stream.js.orig
+++ lib/winston/transports/stream.js
@@ -7,7 +7,7 @@
 
 'use strict';
 
-const isStream = require('is-stream');
+const { isStream } = require('is-stream');
 const { MESSAGE } = require('triple-beam');
 const os = require('os');
 const TransportStream = require('winston-transport');
