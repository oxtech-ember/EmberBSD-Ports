$NetBSD$

Load BLE only when the optional Bleak dependency is available. This package
does not install BLE support; keep serial and TCP commands available.

--- meshtastic/__main__.py.orig
+++ meshtastic/__main__.py
@@ -45,7 +45,12 @@
 import meshtastic.tcp_interface
 
 from meshtastic import BROADCAST_ADDR, mt_config, remote_hardware
-from meshtastic.ble_interface import BLEInterface
+try:
+    from meshtastic.ble_interface import BLEInterface
+except ImportError as e:
+    if e.name != "bleak":
+        raise
+    BLEInterface = None
 from meshtastic.mesh_interface import MeshInterface
 try:
     from meshtastic.powermon import (
@@ -1636,6 +1641,8 @@
                 mt_config.logfile = logfile
 
             subscribe()
+            if (args.ble_scan or args.ble) and BLEInterface is None:
+                meshtastic.util.our_exit("BLE support is not installed.", 1)
             if args.ble_scan:
                 logger.debug("BLE scan starting")
                 for x in BLEInterface.scan():
