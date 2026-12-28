# Origin: EmberBSD contributors (AI-assisted).

Accept the native Ports installation. Let the package manager own its dependencies.

--- homeassistant/__main__.py.orig
+++ homeassistant/__main__.py
@@ -9,14 +9,14 @@
 
 from .backup_restore import restore_backup
 from .const import REQUIRED_PYTHON_VER, RESTART_EXIT_CODE, __version__
-from .util.package import is_docker_env, is_virtual_env
+from .util.package import is_docker_env, is_ports_install, is_virtual_env
 
 FAULT_LOG_FILENAME = "home-assistant.log.fault"
 
 
 def validate_environment() -> None:
     """Validate that Home Assistant is started from a container or a venv."""
-    if not is_virtual_env() and not is_docker_env():
+    if not is_ports_install() and not is_virtual_env() and not is_docker_env():
         print(
             "Home Assistant must be run in a Python virtual environment or a container.",
             file=sys.stderr,
@@ -26,7 +26,7 @@
 
 def validate_os() -> None:
     """Validate that Home Assistant is running in a supported operating system."""
-    if not sys.platform.startswith(("darwin", "linux")):
+    if not is_ports_install() and not sys.platform.startswith(("darwin", "linux")):
         print(
             "Home Assistant only supports Linux, OSX and Windows using WSL",
             file=sys.stderr,
@@ -167,6 +167,8 @@
     validate_environment()
 
     args = get_arguments()
+    if is_ports_install():
+        args.skip_pip = True
 
     if not args.ignore_os_check:
         validate_os()
