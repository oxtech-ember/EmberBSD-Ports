# Origin: EmberBSD contributors (AI-assisted).

Read the installed distribution metadata without invoking a second package manager.

--- homeassistant/util/package.py.orig
+++ homeassistant/util/package.py
@@ -2,7 +2,7 @@
 
 import asyncio
 from functools import cache
-from importlib.metadata import PackageNotFoundError, version
+from importlib.metadata import PackageNotFoundError, distributions, version
 import logging
 import os
 from pathlib import Path
@@ -25,6 +25,20 @@
 
     name: str
     version: str
+
+
+def is_ports_install() -> bool:
+    """Check the package location and the target interpreter."""
+    return sys.platform.startswith("netbsd") and Path(__file__).resolve().is_relative_to(
+        Path(sys.prefix).resolve()
+    )
+
+
+def _installed_ports() -> list[InstalledPackage]:
+    return [
+        InstalledPackage(name=dist.name, version=dist.version)
+        for dist in distributions() if dist.name and dist.version
+    ]
 
 
 def is_virtual_env() -> bool:
@@ -224,6 +238,8 @@
 
     Returns a list of InstalledPackage dicts with 'name' and 'version' keys.
     """
+    if is_ports_install():
+        return await asyncio.to_thread(_installed_ports)
     args = [sys.executable, "-m", "uv", "pip", "list", "--format", "json"]
     process = await asyncio.create_subprocess_exec(
         *args,
