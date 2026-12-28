$NetBSD: patch-maturin_____init____.py,v 1.4 2026/05/10 07:40:11 adam Exp $
# Origin: EmberBSD contributors (AI-assisted).

Use the Python-specific executable for the PEP 517 and module commands.

--- maturin/__init__.py.orig
+++ maturin/__init__.py
@@ -94,6 +94,9 @@
     return shlex.split(value, posix=True)
 
 
+_EXE_NAME = f"maturin-{sys.version_info.major}.{sys.version_info.minor}"
+
+
 def _find_maturin_script_in_distribution(exe_name: str) -> str | None:
     """Return the `maturin` script installed by the distribution this module was imported from."""
     try:
@@ -126,11 +129,11 @@
     So prefer the script recorded by this package's own distribution, then `PATH`, and
     only then the active scheme's scripts directory (e.g. a non-activated virtualenv).
     """
-    exe_name = "maturin.exe" if sys.platform == "win32" else "maturin"
+    exe_name = _EXE_NAME
     candidate = _find_maturin_script_in_distribution(exe_name)
     if candidate:
         return candidate
-    on_path = shutil.which("maturin")
+    on_path = shutil.which(exe_name)
     if on_path:
         return on_path
     scripts_dir = sysconfig.get_path("scripts")
@@ -138,7 +141,7 @@
         candidate = os.path.join(scripts_dir, exe_name)
         if os.path.isfile(candidate):
             return candidate
-    return "maturin"
+    return exe_name
 
 
 def get_config() -> dict[str, Any]:
