# Origin: EmberBSD contributors (AI-assisted).

Keep the asynchronous callback context for the lifetime of the poller.

--- src/poller.h.orig
+++ src/poller.h
@@ -14,6 +14,7 @@
   ~Poller();
 
  private:
+  Napi::AsyncContext context;
   int fd;
   uv_poll_t* poll_handle = nullptr;
 	Napi::FunctionReference callback;
