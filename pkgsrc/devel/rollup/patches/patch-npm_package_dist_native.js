$NetBSD$

Select the source-built NetBSD N-API bindings for arm64 and x64.
Origin: EmberBSD contributors (AI-assisted).

--- npm/package/dist/native.js.orig
+++ npm/package/dist/native.js
@@ -76,6 +76,10 @@
 		s390x: { base: 'linux-s390x-gnu', musl: null },
 		x64: { base: 'linux-x64-gnu', musl: 'linux-x64-musl' }
 	},
+	netbsd: {
+		arm64: { base: 'netbsd-arm64' },
+		x64: { base: 'netbsd-x64' }
+	},
 	openbsd: {
 		x64: { base: 'openbsd-x64' }
 	},
