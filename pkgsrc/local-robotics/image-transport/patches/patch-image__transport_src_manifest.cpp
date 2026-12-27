$NetBSD$

Use the factory type information from libimage_transport for both raw plugins.
This keeps dynamic_cast valid when a component loads the transport locally.
Origin: EmberBSD contributors (AI-assisted).

--- image_transport/src/manifest.cpp.orig
+++ image_transport/src/manifest.cpp
@@ -31,5 +31,8 @@
 #include "image_transport/raw_publisher.hpp"
 #include "image_transport/raw_subscriber.hpp"
 
+extern template class class_loader::impl::AbstractMetaObject<image_transport::PublisherPlugin>;
+extern template class class_loader::impl::AbstractMetaObject<image_transport::SubscriberPlugin>;
+
 PLUGINLIB_EXPORT_CLASS(image_transport::RawPublisher, image_transport::PublisherPlugin)
 PLUGINLIB_EXPORT_CLASS(image_transport::RawSubscriber, image_transport::SubscriberPlugin)
