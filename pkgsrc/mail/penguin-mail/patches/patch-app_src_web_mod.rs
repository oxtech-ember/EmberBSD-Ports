# Origin: Penguin Mail upstream contributors; NetBSD adaptation for EmberBSD.
# Keep the native GTK/WebKitGTK path for NetBSD and use system SQLite.
--- a/app/src/web/mod.rs
+++ b/app/src/web/mod.rs
@@ -19,9 +19,9 @@
 mod macos;
 #[cfg(target_os = "macos")]
 pub use macos::*;
-#[cfg(target_os = "linux")]
+#[cfg(any(target_os = "linux", target_os = "netbsd"))]
 mod webkitgtk;
-#[cfg(target_os = "linux")]
+#[cfg(any(target_os = "linux", target_os = "netbsd"))]
 pub use webkitgtk::*;
 #[cfg(target_os = "windows")]
 mod windows;
