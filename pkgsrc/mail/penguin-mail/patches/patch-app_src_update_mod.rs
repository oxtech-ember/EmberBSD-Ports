# Origin: Penguin Mail upstream contributors; NetBSD adaptation for EmberBSD.
# Keep the native GTK/WebKitGTK path for NetBSD and use system SQLite.
--- a/app/src/update/mod.rs
+++ b/app/src/update/mod.rs
@@ -226,7 +226,7 @@
             .body(&gettext("Install it now, or later from the tray."))
             .icon(APP_ID)
             .action("install", &gettext("Install"));
-        #[cfg(target_os = "linux")]
+        #[cfg(any(target_os = "linux", target_os = "netbsd"))]
         notification.hint(notify_rust::Hint::DesktopEntry(APP_ID.into()));
         // Without it Windows files the toast under PowerShell.
         #[cfg(windows)]
@@ -251,7 +251,7 @@
             .appname("Penguin Mail")
             .summary(&summary)
             .icon(APP_ID);
-        #[cfg(target_os = "linux")]
+        #[cfg(any(target_os = "linux", target_os = "netbsd"))]
         notification.hint(notify_rust::Hint::DesktopEntry(APP_ID.into()));
         #[cfg(windows)]
         notification.app_id(APP_ID);
