$NetBSD$

Select the available glibmm 2.68 ABI and replace its removed TimeVal type.

--- bindings/cxx/include/libsigrokcxx/libsigrokcxx.hpp.orig
+++ bindings/cxx/include/libsigrokcxx/libsigrokcxx.hpp
@@ -79,6 +79,7 @@
 G_GNUC_END_IGNORE_DEPRECATIONS
 
 #include <stdexcept>
+#include <chrono>
 #include <memory>
 #include <vector>
 #include <map>
@@ -273,7 +274,7 @@
 	std::shared_ptr<UserDevice> create_user_device(
 		std::string vendor, std::string model, std::string version);
 	/** Create a header packet. */
-	std::shared_ptr<Packet> create_header_packet(Glib::TimeVal start_time);
+	std::shared_ptr<Packet> create_header_packet(std::chrono::system_clock::time_point start_time);
 	/** Create a meta packet. */
 	std::shared_ptr<Packet> create_meta_packet(
 		std::map<const ConfigKey *, Glib::VariantBase> config);
@@ -710,7 +711,7 @@
 	/* Feed version number. */
 	int feed_version() const;
 	/* Start time of this session. */
-	Glib::TimeVal start_time() const;
+	std::chrono::system_clock::time_point start_time() const;
 private:
 	explicit Header(const struct sr_datafeed_header *structure);
 	~Header();
