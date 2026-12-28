# Origin: EmberBSD contributors (AI-assisted).

Ignore the numeric sentinel for an unset SOABI platform in target sysconfig.

--- src/python_interpreter/resolver.rs.orig
+++ src/python_interpreter/resolver.rs
@@ -981,7 +981,8 @@
         let soabi = data.get("SOABI");
         let soabi_platform = data
             .get("SOABI_PLATFORM")
-            .filter(|s| !s.is_empty())
+            // CPython records an unset platform as integer zero in sysconfig.
+            .filter(|s| !s.is_empty() && s.as_str() != "0")
             .cloned();
         let interpreter_kind = soabi
             .and_then(|tag| {
