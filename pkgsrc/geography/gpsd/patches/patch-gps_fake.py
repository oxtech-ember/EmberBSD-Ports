$NetBSD$

Decode gpsfake serial parameters before indexing. Python 3 indexes bytes
as integers and the serial setup code expects a text parity flag.

--- gps/fake.py.orig
+++ gps/fake.py
@@ -189,17 +189,17 @@
                     # "#Serial:' -- Change serial parameters
                     packet = packet[1:].strip()
                     try:
-                        (_xx, baud, params) = packet.split()
+                        (_xx, baud, params) = packet.decode("ascii").split()
                         baud = int(baud)
-                        if params[0] in (b'7', b'8'):
+                        if params[0] in ('7', '8'):
                             databits = int(params[0])
                         else:
                             raise ValueError
-                        if params[1] in (b'N', b'O', b'E'):
+                        if params[1] in ('N', 'O', 'E'):
                             parity = params[1]
                         else:
                             raise ValueError
-                        if params[2] in (b'1', b'2'):
+                        if params[2] in ('1', '2'):
                             stopbits = int(params[2])
                         else:
                             raise ValueError
