# Origin: EmberBSD contributors (AI-assisted).

Use the Python-specific executable for the PEP 517 and module commands.

--- maturin/__main__.py.orig
+++ maturin/__main__.py
@@ -6,11 +6,11 @@
 import sysconfig
 from pathlib import Path
 
-from . import _find_maturin_script_in_distribution
+from . import _EXE_NAME, _find_maturin_script_in_distribution
 
 
 def get_maturin_path() -> Path | None:
-    exe_name = "maturin.exe" if sys.platform == "win32" else "maturin"
+    exe_name = _EXE_NAME
 
     # Prefer the script installed by this package's own distribution, then PATH,
     # and only then sysconfig scripts directories (pip's isolated build env exposes
@@ -19,7 +19,7 @@
     if from_dist:
         return Path(from_dist)
 
-    on_path = shutil.which("maturin")
+    on_path = shutil.which(exe_name)
     if on_path:
         return Path(on_path)
 
