# Origin: EmberBSD contributors (AI-assisted).

Reuse the cloud connection check. Apply proxy validation to all local requests.

--- homeassistant/components/http/forwarded.py.orig
+++ homeassistant/components/http/forwarded.py
@@ -6,9 +6,10 @@
 
 from aiohttp.hdrs import X_FORWARDED_FOR, X_FORWARDED_HOST, X_FORWARDED_PROTO
 from aiohttp.web import Application, HTTPBadRequest, Request, StreamResponse, middleware
-from hass_nabucasa import remote
 
 from homeassistant.core import callback
+from homeassistant.helpers.http import KEY_HASS
+from homeassistant.helpers.network import is_cloud_connection
 
 _LOGGER = logging.getLogger(__name__)
 
@@ -76,7 +77,7 @@
     ) -> StreamResponse:
         """Process forwarded data by a reverse proxy."""
         # Skip requests from Remote UI
-        if remote.is_cloud_request.get():
+        if is_cloud_connection(request.app[KEY_HASS]):
             return await handler(request)
 
         # Handle X-Forwarded-For
