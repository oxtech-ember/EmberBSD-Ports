# Origin: Penguin Mail upstream contributors; NetBSD adaptation for EmberBSD.
# Keep the native GTK/WebKitGTK path for NetBSD and use system SQLite.
--- a/app/src/unsubscribe_page.rs
+++ b/app/src/unsubscribe_page.rs
@@ -30,7 +30,7 @@
 mod hidden;
 mod rules;
 mod run;
-#[cfg(target_os = "linux")]
+#[cfg(any(target_os = "linux", target_os = "netbsd"))]
 mod webkit;
 #[cfg(target_os = "windows")]
 mod windows;
@@ -44,7 +44,7 @@
 mod tests;
 
 /// The hidden page that loads a real unsubscribe page.
-#[cfg(target_os = "linux")]
+#[cfg(any(target_os = "linux", target_os = "netbsd"))]
 pub type PageBrowser = hidden::Hidden<webkit::WebkitEngine>;
 /// The hidden page that loads a real unsubscribe page.
 #[cfg(target_os = "macos")]
