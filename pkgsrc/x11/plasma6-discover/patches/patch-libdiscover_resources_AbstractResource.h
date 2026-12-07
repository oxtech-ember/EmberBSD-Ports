$NetBSD$

Allow live resource metadata to notify QML bindings.

--- libdiscover/resources/AbstractResource.h.orig
+++ libdiscover/resources/AbstractResource.h
@@ -59,11 +59,11 @@
 class DISCOVERCOMMON_EXPORT AbstractResource : public QObject
 {
     Q_OBJECT
-    Q_PROPERTY(QString name READ name CONSTANT)
+    Q_PROPERTY(QString name READ name NOTIFY metadataChanged)
     Q_PROPERTY(QString packageName READ packageName CONSTANT)
-    Q_PROPERTY(QString comment READ comment CONSTANT)
+    Q_PROPERTY(QString comment READ comment NOTIFY metadataChanged)
     Q_PROPERTY(QVariant icon READ icon NOTIFY iconChanged)
-    Q_PROPERTY(bool canExecute READ canExecute CONSTANT)
+    Q_PROPERTY(bool canExecute READ canExecute NOTIFY metadataChanged)
     Q_PROPERTY(State state READ state NOTIFY stateChanged)
     Q_PROPERTY(QString status READ status NOTIFY stateChanged)
     Q_PROPERTY(QUrl homepage READ homepage CONSTANT)
@@ -79,8 +79,8 @@
     Q_PROPERTY(bool isInstalled READ isInstalled NOTIFY stateChanged)
     Q_PROPERTY(QJsonArray licenses READ licenses NOTIFY licensesChanged)
     Q_PROPERTY(QString longDescription READ longDescription NOTIFY longDescriptionChanged)
-    Q_PROPERTY(QString origin READ origin CONSTANT)
-    Q_PROPERTY(QString displayOrigin READ displayOrigin CONSTANT)
+    Q_PROPERTY(QString origin READ origin NOTIFY metadataChanged)
+    Q_PROPERTY(QString displayOrigin READ displayOrigin NOTIFY metadataChanged)
     Q_PROPERTY(quint64 size READ size NOTIFY sizeChanged)
     Q_PROPERTY(QString sizeDescription READ sizeDescription NOTIFY sizeChanged)
     Q_PROPERTY(QString installedVersion READ installedVersion NOTIFY versionsChanged)
@@ -104,7 +104,7 @@
     Q_PROPERTY(QStringList bottomObjects READ bottomObjects CONSTANT)
     Q_PROPERTY(QString verifiedMessage READ verifiedMessage CONSTANT)
     Q_PROPERTY(QString verifiedIconName READ verifiedIconName CONSTANT)
-    Q_PROPERTY(Type type READ type CONSTANT)
+    Q_PROPERTY(Type type READ type NOTIFY metadataChanged)
 
     // Resolve circular dependency for QObject* properties in both classes
     Q_MOC_INCLUDE("resources/AbstractResourcesBackend.h")
@@ -336,6 +336,7 @@
     /// response to the fetchScreenshots method
     void screenshotsFetched(const Screenshots &screenshots);
     void changelogFetched(const QString &changelog);
+    void metadataChanged();
 
 private:
     void reportNewState();
