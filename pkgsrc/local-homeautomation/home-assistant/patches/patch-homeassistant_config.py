# Origin: EmberBSD contributors (AI-assisted).

Create the native profile only when Home Assistant writes a new configuration.

--- homeassistant/config.py.orig
+++ homeassistant/config.py
@@ -58,6 +58,15 @@
 # Load frontend themes from the themes folder
 frontend:
   themes: !include_dir_merge_named themes
+
+automation: !include {AUTOMATION_CONFIG_PATH}
+script: !include {SCRIPT_CONFIG_PATH}
+scene: !include {SCENE_CONFIG_PATH}
+"""
+PORTS_CONFIG = f"""
+# Listen on this host until the administrator sets a network address.
+http:
+  server_host: 127.0.0.1
 
 automation: !include {AUTOMATION_CONFIG_PATH}
 script: !include {SCRIPT_CONFIG_PATH}
@@ -175,7 +184,9 @@
     # So we're hard coding a YAML template.
     try:
         with open(config_path, "w", encoding="utf8") as config_file:
-            config_file.write(DEFAULT_CONFIG)
+            from .util.package import is_ports_install
+
+            config_file.write(PORTS_CONFIG if is_ports_install() else DEFAULT_CONFIG)
 
         if not os.path.isfile(secret_path):
             with open(secret_path, "w", encoding="utf8") as secret_file:
