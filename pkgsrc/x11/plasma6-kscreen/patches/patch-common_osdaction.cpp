$NetBSD$

Make the external output the source of "Mirror screens" on a laptop.

Upstream makes the built-in panel the source. The external monitor then shows
the picture of the panel with borders when the aspect ratios differ. With this
patch the monitor is full, and the borders are on the panel. The choice
"Replica of" in System Settings does not change.

--- common/osdaction.cpp.orig
+++ common/osdaction.cpp
@@ -71,9 +71,13 @@
     case KScreen::OsdAction::Action::Clone: {
         internal->setEnabled(true);
         external->setEnabled(true);
-        // KWin deals with modes, we just set the replication source
-        external->setReplicationSource(internal->id());
-        internal->setReplicationSource(0);
+        // KWin deals with modes, we just set the replication source.
+        // The external output is the source: it is full, and the borders of a
+        // different aspect ratio are on the built-in panel.
+        internal->setReplicationSource(external->id());
+        external->setReplicationSource(0);
+        external->setPos(QPoint());
+        internal->setPos(QPoint());
         break;
     }
     case KScreen::OsdAction::Action::ExtendRight: {
