$NetBSD$

Select the source-built EmberBSD/NetBSD N-API binding through the upstream
loader. Keep its missing-module and dlopen diagnostics. In this file
__require() returns require, so call its result with the module path.

--- npm/package/dist/shared/binding-Dv--ZLtl.mjs.orig
+++ npm/package/dist/shared/binding-Dv--ZLtl.mjs
@@ -256,6 +256,20 @@
 					loadErrors.push(e);
 				}
 			} else loadErrors.push(/* @__PURE__ */ new Error(`Unsupported architecture on FreeBSD: ${process.arch}`));
+		} else if (process.platform === "netbsd") {
+			if (process.arch === "x64") {
+				try {
+					return (/* @__PURE__ */ __require())("./rolldown-binding.netbsd-x64.node");
+				} catch (e) {
+					loadErrors.push(e);
+				}
+			} else if (process.arch === "arm64") {
+				try {
+					return (/* @__PURE__ */ __require())("./rolldown-binding.netbsd-arm64.node");
+				} catch (e) {
+					loadErrors.push(e);
+				}
+			} else loadErrors.push(/* @__PURE__ */ new Error(`Unsupported architecture on NetBSD: ${process.arch}`));
 		} else if (process.platform === "linux") {
 			if (process.arch === "x64") {
 				if (isMusl()) {
