$NetBSD$

Use current standalone Asio executor, context, resolver, and timer APIs.

Origin: EmberBSD (AI-assisted).

--- websocketpp/transport/asio/security/none.hpp
+++ websocketpp/transport/asio/security/none.hpp
@@ -63,9 +63,9 @@
     typedef lib::shared_ptr<type> ptr;

     /// Type of a pointer to the Asio io_service being used
-    typedef lib::asio::io_service* io_service_ptr;
+    typedef lib::asio::io_context* io_service_ptr;
     /// Type of a pointer to the Asio io_service strand being used
-    typedef lib::shared_ptr<lib::asio::io_service::strand> strand_ptr;
+    typedef lib::shared_ptr<lib::asio::io_context::strand> strand_ptr;
     /// Type of the ASIO socket being used
     typedef lib::asio::ip::tcp::socket socket_type;
     /// Type of a shared pointer to the socket being used.
