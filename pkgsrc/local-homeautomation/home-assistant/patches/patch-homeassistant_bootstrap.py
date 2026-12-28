# Origin: EmberBSD contributors (AI-assisted).

Use the installed services by default. Keep explicit integrations from YAML and the UI.

--- homeassistant/bootstrap.py.orig
+++ homeassistant/bootstrap.py
@@ -121,7 +121,7 @@
     HomeAssistantLogFormatter,
     async_activate_log_queue_handler,
 )
-from .util.package import is_docker_env
+from .util.package import is_docker_env, is_ports_install
 from .util.system_info import is_official_image
 
 with contextlib.suppress(ImportError):
@@ -281,6 +281,15 @@
     "vibration",
     "window",
 }
+PORTS_DEFAULT_INTEGRATIONS = {
+    "analytics",
+    "automation",
+    "frontend",
+    "logger",
+    "network",
+    "recorder",
+    "system_log",
+}
 DEFAULT_INTEGRATIONS_RECOVERY_MODE = {
     # These integrations are set up if recovery mode is activated.
     "backup",
@@ -759,7 +768,9 @@
 
     # Add config entry and default domains
     if not hass.config.recovery_mode:
-        domains.update(DEFAULT_INTEGRATIONS)
+        domains.update(
+            PORTS_DEFAULT_INTEGRATIONS if is_ports_install() else DEFAULT_INTEGRATIONS
+        )
         domains.update(hass.config_entries.async_domains())
     else:
         domains.update(DEFAULT_INTEGRATIONS_RECOVERY_MODE)
