$NetBSD$

Export the subscriber factory from the transport library for local plugin loads.
Origin: EmberBSD contributors (AI-assisted).

--- image_transport/src/subscriber.cpp.orig
+++ image_transport/src/subscriber.cpp
@@ -171,3 +171,6 @@
 }
 
 }  // namespace image_transport
+
+// Share the factory type with dynamically loaded transports.
+template class class_loader::impl::AbstractMetaObject<image_transport::SubscriberPlugin>;
