$NetBSD$

Select the available glibmm 2.68 ABI and replace its removed TimeVal type.

--- bindings/cxx/classes.cpp.orig
+++ bindings/cxx/classes.cpp
@@ -20,7 +20,11 @@
 /* Needed for isascii(), as used in the GNU libstdc++ headers */
 /* Needed in strutil.c for POSIX.1-2008 locale functions */
 #ifndef _XOPEN_SOURCE
 #define _XOPEN_SOURCE 700
 #endif
+#if !defined(_POSIX_C_SOURCE) || _POSIX_C_SOURCE < 200809L
+#undef _POSIX_C_SOURCE
+#define _POSIX_C_SOURCE 200809L
+#endif
 
 #include <config.h>
@@ -287,12 +287,17 @@
 		default_delete<UserDevice>{}};
 }
 
-shared_ptr<Packet> Context::create_header_packet(Glib::TimeVal start_time)
-{
+shared_ptr<Packet> Context::create_header_packet(
+		std::chrono::system_clock::time_point start_time)
+{
+	const auto since_epoch = start_time.time_since_epoch();
+	const auto seconds = std::chrono::duration_cast<std::chrono::seconds>(since_epoch);
+	const auto useconds = std::chrono::duration_cast<std::chrono::microseconds>(
+		since_epoch - seconds);
 	auto header = g_new(struct sr_datafeed_header, 1);
 	header->feed_version = 1;
-	header->starttime.tv_sec = start_time.tv_sec;
-	header->starttime.tv_usec = start_time.tv_usec;
+	header->starttime.tv_sec = seconds.count();
+	header->starttime.tv_usec = useconds.count();
 	auto packet = g_new(struct sr_datafeed_packet, 1);
 	packet->type = SR_DF_HEADER;
 	packet->payload = header;
@@ -1154,11 +1159,12 @@
 	return _structure->feed_version;
 }
 
-Glib::TimeVal Header::start_time() const
-{
-	return Glib::TimeVal(
-		_structure->starttime.tv_sec,
-		_structure->starttime.tv_usec);
+std::chrono::system_clock::time_point Header::start_time() const
+{
+	const auto elapsed = std::chrono::seconds(_structure->starttime.tv_sec) +
+		std::chrono::microseconds(_structure->starttime.tv_usec);
+	return std::chrono::system_clock::time_point(
+		std::chrono::duration_cast<std::chrono::system_clock::duration>(elapsed));
 }
 
 Meta::Meta(const struct sr_datafeed_meta *structure) :
