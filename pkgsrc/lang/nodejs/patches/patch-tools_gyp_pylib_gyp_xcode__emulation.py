$NetBSD: patch-tools_gyp_pylib_gyp_xcode__emulation.py,v 1.1 2025/11/13 19:00:14 adam Exp $

Do not generate debugging symbols by default (pkgsrc).
Read selected macOS SDK/Xcode metadata without searching for host tools.
Origin of metadata selection: EmberBSD (AI-assisted), not submitted upstream.

--- tools/gyp/pylib/gyp/xcode_emulation.py.orig
+++ tools/gyp/pylib/gyp/xcode_emulation.py
@@ -10,6 +10,7 @@
 import copy
 import os
 import os.path
+import plistlib
 import re
 import shlex
 import subprocess
@@ -26,6 +27,56 @@
 # Populated lazily by GetXcodeArchsDefault, to an |XcodeArchsDefault| instance
 # corresponding to the installed version of Xcode.
 XCODE_ARCHS_DEFAULT_CACHE = None
+
+
+SELECTED_MACOS_CACHE = None
+
+
+def _SelectedMacOSMetadata():
+    """Read explicitly selected host ABI metadata without tool discovery."""
+    global SELECTED_MACOS_CACHE
+    sdk = os.environ.get("GYP_MACOS_SDK_PATH", "")
+    xcode_plist = os.environ.get("GYP_XCODE_VERSION_PLIST", "")
+    if not sdk and not xcode_plist:
+        return None
+    inputs = (sdk, xcode_plist)
+    if SELECTED_MACOS_CACHE and SELECTED_MACOS_CACHE["inputs"] == inputs:
+        return SELECTED_MACOS_CACHE
+    if not all(os.path.isabs(path) for path in inputs):
+        raise GypError("GYP_MACOS_SDK_PATH and GYP_XCODE_VERSION_PLIST must both be absolute paths")
+    try:
+        with open(os.path.join(sdk, "SDKSettings.plist"), "rb") as stream:
+            settings = plistlib.load(stream)
+        with open(xcode_plist, "rb") as stream:
+            xcode = plistlib.load(stream)
+        version = settings["Version"]
+        name = settings["CanonicalName"]
+        xcode_version = xcode["CFBundleShortVersionString"]
+        xcode_build = xcode["ProductBuildVersion"]
+        if (not isinstance(version, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+){0,2}", version)
+                or name != "macosx" + version
+                or not isinstance(xcode_version, str)
+                or not re.fullmatch(r"[0-9]+(?:\.[0-9]+){0,2}", xcode_version)
+                or not isinstance(xcode_build, str)
+                or not re.fullmatch(r"[A-Za-z0-9]+", xcode_build)):
+            raise ValueError("invalid macOS SDK or Xcode version metadata")
+    except (OSError, ValueError, KeyError, TypeError) as error:
+        raise GypError("Cannot read selected macOS metadata: " + str(error)) from error
+    parts = xcode_version.split(".")
+    parts[0] = parts[0].zfill(2)
+    SELECTED_MACOS_CACHE = {
+        "inputs": inputs, "path": sdk, "name": name, "version": version,
+        "xcode_version": ("".join(parts) + "00")[:4], "xcode_build": xcode_build,
+    }
+    return SELECTED_MACOS_CACHE
+
+
+def _CheckSelectedMacOSSDK(metadata, sdk):
+    if sdk in ("", "macosx", metadata["name"], metadata["path"]):
+        return
+    if os.path.isabs(sdk) and os.path.realpath(sdk) == os.path.realpath(metadata["path"]):
+        return
+    raise GypError("SDKROOT does not match GYP_MACOS_SDK_PATH: " + sdk)
 
 
 def XcodeArchsVariableMapping(archs, archs_including_64_bit=None):
@@ -514,6 +565,14 @@
         )
 
     def _GetSdkVersionInfoItem(self, sdk, infoitem):
+        metadata = _SelectedMacOSMetadata()
+        if metadata:
+            _CheckSelectedMacOSSDK(metadata, sdk)
+            if infoitem == "--show-sdk-path":
+                return metadata["path"]
+            if infoitem == "--show-sdk-version":
+                return metadata["version"]
+            raise GypError("Selected macOS metadata does not provide " + infoitem)
         # xcodebuild requires Xcode and can't run on Command Line Tools-only
         # systems from 10.7 onward.
         # Since the CLT has no SDK paths anyway, returning None is the
@@ -539,6 +598,10 @@
 
     def _SdkPath(self, configname=None):
         sdk_root = self._SdkRoot(configname)
+        metadata = _SelectedMacOSMetadata()
+        if metadata:
+            _CheckSelectedMacOSSDK(metadata, sdk_root)
+            return metadata["path"]
         if sdk_root.startswith("/"):
             return sdk_root
         return self._XcodeSdkPath(sdk_root)
@@ -605,7 +668,7 @@
 
         self._Appendf(cflags, "GCC_OPTIMIZATION_LEVEL", "-O%s", default="s")
 
-        if self._Test("GCC_GENERATE_DEBUGGING_SYMBOLS", "YES", default="YES"):
+        if self._Test("GCC_GENERATE_DEBUGGING_SYMBOLS", "YES", default="NO"):
             dbg_format = self._Settings().get("DEBUG_INFORMATION_FORMAT", "dwarf")
             if dbg_format == "dwarf":
                 cflags.append("-gdwarf-2")
@@ -1097,7 +1160,7 @@
         # For static libraries, no dSYMs are created.
         result = []
         if (
-            self._Test("GCC_GENERATE_DEBUGGING_SYMBOLS", "YES", default="YES")
+            self._Test("GCC_GENERATE_DEBUGGING_SYMBOLS", "YES", default="NO")
             and self._Test(
                 "DEBUG_INFORMATION_FORMAT", "dwarf-with-dsym", default="dwarf"
             )
@@ -1343,6 +1406,9 @@
         project, then the environment variable was empty. Starting with this
         version, Xcode uses the name of the newest SDK installed.
         """
+        metadata = _SelectedMacOSMetadata()
+        if metadata:
+            return metadata["name"]
         xcode_version, _ = XcodeVersion()
         if xcode_version < "0500":
             return ""
@@ -1481,6 +1547,9 @@
 
 def XcodeVersion():
     """Returns a tuple of version and build version of installed Xcode."""
+    metadata = _SelectedMacOSMetadata()
+    if metadata:
+        return metadata["xcode_version"], metadata["xcode_build"]
     # `xcodebuild -version` output looks like
     #    Xcode 4.6.3
     #    Build version 4H1503
