# Origin: EmberBSD contributors (AI-assisted).

Use the Bluetooth discovery type only when checking annotations.

--- homeassistant/helpers/config_entry_oauth2_flow.py.orig
+++ homeassistant/helpers/config_entry_oauth2_flow.py
@@ -15,10 +15,9 @@
 import logging
 import secrets
 import time
-from typing import Any, ClassVar, Self, cast, override
+from typing import TYPE_CHECKING, Any, ClassVar, Self, cast, override
 
 from aiohttp import ClientError, client, web
-from habluetooth import BluetoothServiceInfoBleak
 import jwt
 import probatio
 from yarl import URL
@@ -44,6 +43,9 @@
 from .service_info.dhcp import DhcpServiceInfo
 from .service_info.ssdp import SsdpServiceInfo
 from .service_info.zeroconf import ZeroconfServiceInfo
+
+if TYPE_CHECKING:
+    from habluetooth import BluetoothServiceInfoBleak
 
 _LOGGER = logging.getLogger(__name__)
 
