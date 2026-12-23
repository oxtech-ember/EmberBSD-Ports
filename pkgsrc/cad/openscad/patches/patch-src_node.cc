$NetBSD$

Use the C++17 callable adapter for the progress callback.
Origin: EmberBSD (AI-assisted).

--- src/node.cc.orig
+++ src/node.cc
@@ -105,5 +105,5 @@
 void AbstractNode::progress_prepare()
 {
-	std::for_each(this->children.begin(), this->children.end(), std::mem_fun(&AbstractNode::progress_prepare));
+	std::for_each(this->children.begin(), this->children.end(), std::mem_fn(&AbstractNode::progress_prepare));
 	this->progress_mark = ++progress_report_count;
 }
