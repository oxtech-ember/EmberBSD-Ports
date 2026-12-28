# Origin: EmberBSD contributors (AI-assisted).

Use the Node.js environment loop. Preserve pending events when another
listener starts. Run the JavaScript promise queue after each libuv event.

--- src/poller.cpp.orig
+++ src/poller.cpp
@@ -2,7 +2,8 @@
 #include <uv.h>
 #include "./poller.h"
 
-Poller::Poller (const Napi::CallbackInfo &info) : Napi::ObjectWrap<Poller>(info)
+Poller::Poller (const Napi::CallbackInfo &info) : Napi::ObjectWrap<Poller>(info),
+    context(info.Env(), "serialport.poll")
   {
   Napi::Env env = info.Env();
   Napi::HandleScope scope(env);
@@ -19,10 +20,15 @@
   }
   this->callback = Napi::Persistent(info[1].As<Napi::Function>());
 
+  uv_loop_t *loop = nullptr;
+  if (napi_get_uv_event_loop(env, &loop) != napi_ok || loop == nullptr) {
+    Napi::Error::New(env, "Cannot get the Node.js event loop").ThrowAsJavaScriptException();
+    return;
+  }
   this->poll_handle = new uv_poll_t();
   memset(this->poll_handle, 0, sizeof(uv_poll_t));
   poll_handle->data = this;
-  int status = uv_poll_init(uv_default_loop(), poll_handle, fd);
+  int status = uv_poll_init(loop, poll_handle, fd);
   if (0 != status) {
     Napi::Error::New(env, uv_strerror(status)).ThrowAsJavaScriptException();
     return;
@@ -51,8 +57,14 @@
 void Poller::poll(Napi::Env env, int events) {
   Napi::HandleScope scope(env);
   // fprintf(stdout, "Poller:poll for %d\n", events);
-  this->events = this->events | events;
-  int status = uv_poll_start(this->poll_handle, events, Poller::onData);
+  int status;
+  if (events == 0) {
+    this->events = 0;
+    status = uv_poll_stop(this->poll_handle);
+  } else {
+    this->events |= events;
+    status = uv_poll_start(this->poll_handle, this->events, Poller::onData);
+  }
   if (0 != status) {
     Napi::Error::New(env, uv_strerror(status)).ThrowAsJavaScriptException();
   }
@@ -62,6 +74,7 @@
 void Poller::stop(Napi::Env env) {
   Napi::HandleScope scope(env);
   int status = uv_poll_stop(this->poll_handle);
+  this->events = 0;
   if (0 != status) {
     Napi::Error::New(env, uv_strerror(status)).ThrowAsJavaScriptException();
   }
@@ -81,13 +94,21 @@
   if (0 != status) {
     // fprintf(stdout, "OnData Error status=%s events=%d\n", uv_strerror(status), events);
     obj->_stop(); // doesn't matter if this errors
-    obj->callback.Call({Napi::Error::New(env, uv_strerror(status)).Value(), env.Undefined()});
+    obj->events = 0;
+    obj->callback.MakeCallback(obj->Value(),
+        {Napi::Error::New(env, uv_strerror(status)).Value(), env.Undefined()}, obj->context);
   } else {
     // fprintf(stdout, "OnData status=%d events=%d subscribed=%d\n", status, events, obj->events);
     // remove triggered events from the poll
-    int newEvents = obj->events & ~events;
-    obj->poll(env, newEvents);
-    obj->callback.Call({env.Null(), Napi::Number::New(env, events)});
+    obj->events &= ~events;
+    if (obj->events == 0) {
+      obj->_stop();
+    } else {
+      obj->poll(env, obj->events);
+    }
+    // Run the promise continuations before libuv waits for another event.
+    obj->callback.MakeCallback(obj->Value(),
+        {env.Null(), Napi::Number::New(env, events)}, obj->context);
   }
 
 }
