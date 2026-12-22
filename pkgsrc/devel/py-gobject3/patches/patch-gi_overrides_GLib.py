$NetBSD$

Origin: EmberBSD (AI-assisted).
Share the subject owner with boxed copies and references.

--- gi/overrides/GLib.py.orig
+++ gi/overrides/GLib.py
@@ -607,6 +607,23 @@
     __all__.append(attr)
 
 
+class MatchInfo(GLib.MatchInfo):
+    # Both operations retain the same GMatchInfo and its borrowed string.
+    def copy(self):
+        result = super().copy()
+        result._subject = getattr(self, "_subject", None)
+        return result
+
+    def ref(self):
+        result = super().ref()
+        result._subject = getattr(self, "_subject", None)
+        return result
+
+
+MatchInfo = override(MatchInfo)
+__all__.append("MatchInfo")
+
+
 class MainLoop(GLib.MainLoop):
     @staticmethod
     def __new__(cls: type[Self], context: MainContext | None = None) -> Self:
