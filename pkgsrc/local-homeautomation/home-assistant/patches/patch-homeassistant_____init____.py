# Origin: EmberBSD contributors (AI-assisted).

Enable the upstream JSON adapter in the application process only.

--- homeassistant/__init__.py.orig
+++ homeassistant/__init__.py
@@ -1,4 +1,8 @@
 """Init file for Home Assistant."""
+
+from _meteorjson_orjson import install as _install_json
+
+_install_json()
 
 import httpx2
 import probatio
