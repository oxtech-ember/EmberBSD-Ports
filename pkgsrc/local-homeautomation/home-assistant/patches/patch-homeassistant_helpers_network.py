# Origin: EmberBSD contributors (AI-assisted).

Import the optional cloud client only in the active cloud integration.

--- homeassistant/helpers/network.py.orig
+++ homeassistant/helpers/network.py
@@ -5,7 +5,6 @@
 import logging
 
 from aiohttp import hdrs
-from hass_nabucasa import remote
 import yarl
 
 from homeassistant.core import HomeAssistant
@@ -375,4 +374,6 @@
     if "cloud" not in hass.config.components:
         return False
 
+    from hass_nabucasa import remote
+
     return remote.is_cloud_request.get()
