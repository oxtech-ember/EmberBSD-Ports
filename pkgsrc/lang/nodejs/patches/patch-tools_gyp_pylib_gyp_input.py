$NetBSD$

Python 3.15 removed ast.Str. Keep checked GYP input restricted to strings,
lists and dictionaries, with the original duplicate-key/type diagnostics.
Origin: EmberBSD (AI-assisted); not submitted upstream.

--- tools/gyp/pylib/gyp/input.py.orig
+++ tools/gyp/pylib/gyp/input.py
@@ -189,8 +189,8 @@
     if isinstance(node, ast.Dict):
         dict = {}
         for key, value in zip(node.keys, node.values):
-            assert isinstance(key, ast.Str)
-            key = key.s
+            assert isinstance(key, ast.Constant) and isinstance(key.value, str)
+            key = key.value
             if key in dict:
                 raise GypError(
                     "Key '"
@@ -212,8 +212,8 @@
             kp.append(repr(index))
             children.append(CheckNode(child, kp))
         return children
-    elif isinstance(node, ast.Str):
-        return node.s
+    elif isinstance(node, ast.Constant) and isinstance(node.value, str):
+        return node.value
     else:
         raise TypeError(
             "Unknown AST node at key path '" + ".".join(keypath) + "': " + repr(node)
