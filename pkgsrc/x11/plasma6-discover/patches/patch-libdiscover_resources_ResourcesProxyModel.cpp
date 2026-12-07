$NetBSD$

Repeat active queries when a backend replaces its complete catalog.

--- libdiscover/resources/ResourcesProxyModel.cpp.orig
+++ libdiscover/resources/ResourcesProxyModel.cpp
@@ -734,6 +734,12 @@
 
 void ResourcesProxyModel::refreshBackend(AbstractResourcesBackend *backend, const QVector<QByteArray> &properties)
 {
+    // A complete catalog replacement can change which resources match this query.
+    if (properties.isEmpty()) {
+        if (!m_filters.backend || m_filters.backend == backend)
+            invalidateFilter();
+        return;
+    }
     auto roles = propertiesToRoles(properties);
     const int count = m_displayedResources.count();
 
