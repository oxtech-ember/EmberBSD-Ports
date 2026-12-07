$NetBSD$

Close the detail page before its resource is deleted.

--- discover/qml/ApplicationPage.qml.orig
+++ discover/qml/ApplicationPage.qml
@@ -23,6 +23,19 @@
     clip: true
 
     required property Discover.AbstractResource application
+
+    Connections {
+        target: Discover.ResourcesModel
+        function onResourceRemoved(resource) {
+            if (resource !== appInfo.application)
+                return
+            const stack = applicationWindow().pageStack
+            // The stack removes its page before the backend releases the resource.
+            stack.removePage(appInfo)
+            if (stack.depth === 0)
+                Navigation.openHome()
+        }
+    }
 
     readonly property int visibleReviews: 3
     readonly property int internalSpacings: padding * 2
