$NetBSD$

Use portable atomic operations for shared pointers. Make the Groot monitor optional.
Origin: EmberBSD (AI-assisted). Not submitted upstream.

--- nav2_behavior_tree/src/behavior_tree_engine.cpp.orig
+++ nav2_behavior_tree/src/behavior_tree_engine.cpp
@@ -198,12 +198,18 @@
   BT::Tree * tree,
   uint16_t server_port)
 {
+#ifdef NAV2_WITHOUT_GROOT
+  (void)tree;
+  (void)server_port;
+  throw std::runtime_error("Groot monitoring requires BehaviorTree.CPP with ZeroMQ");
+#else
   // This logger publish status changes using Groot2
   groot_monitor_ = std::make_unique<BT::Groot2Publisher>(*tree, server_port);
 
   // Register common types JSON definitions
   BT::RegisterJsonDefinition<builtin_interfaces::msg::Time>();
   BT::RegisterJsonDefinition<std_msgs::msg::Header>();
+#endif
 }
 
 void
