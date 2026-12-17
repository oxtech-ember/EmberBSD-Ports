# Origin: Penguin Mail upstream contributors; NetBSD adaptation for EmberBSD.
# Keep the native GTK/WebKitGTK path for NetBSD and use system SQLite.
--- a/app/src/main.rs
+++ b/app/src/main.rs
@@ -312,7 +312,7 @@
     language::bind(&early.language);
     // So is the renderer: the web engine reads its environment when its
     // first process starts, and GTK its own before any window.
-    #[cfg(target_os = "linux")]
+    #[cfg(any(target_os = "linux", target_os = "netbsd"))]
     if early.software_rendering {
         web::draw_without_gpu();
     }
