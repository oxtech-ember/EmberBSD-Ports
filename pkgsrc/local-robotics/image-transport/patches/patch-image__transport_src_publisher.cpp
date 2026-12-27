$NetBSD$

Export the publisher factory from the transport library for local plugin loads.
Origin: EmberBSD contributors (AI-assisted).

--- image_transport/src/publisher.cpp.orig
+++ image_transport/src/publisher.cpp
@@ -258,3 +258,6 @@
 }
 
 }  // namespace image_transport
+
+// Share the factory type with dynamically loaded transports.
+template class class_loader::impl::AbstractMetaObject<image_transport::PublisherPlugin>;
