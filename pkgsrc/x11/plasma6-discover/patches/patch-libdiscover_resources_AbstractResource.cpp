$NetBSD$

Refresh the sort key when resource metadata changes.

--- libdiscover/resources/AbstractResource.cpp.orig
+++ libdiscover/resources/AbstractResource.cpp
@@ -22,6 +22,7 @@
     connect(this, &AbstractResource::stateChanged, this, &AbstractResource::sizeChanged);
     connect(this, &AbstractResource::stateChanged, this, &AbstractResource::versionsChanged);
     connect(this, &AbstractResource::stateChanged, this, &AbstractResource::reportNewState);
+    connect(this, &AbstractResource::metadataChanged, this, [this] { m_collatorKey.reset(); });
 }
 
 AbstractResource::~AbstractResource() = default;
