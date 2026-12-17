# Origin: Penguin Mail upstream contributors; NetBSD adaptation for EmberBSD.
# Keep the native GTK/WebKitGTK path for NetBSD and use system SQLite.
--- a/app/src/ui/mod.rs
+++ b/app/src/ui/mod.rs
@@ -422,7 +422,7 @@
 /// returns, and a busy machine can run the first idle turn before it has.
 /// The naming is tried again a little later, until a menu has been
 /// named, so the items never stay without a name.
-#[cfg(target_os = "linux")]
+#[cfg(any(target_os = "linux", target_os = "netbsd"))]
 pub fn name_menu_items_under(widget: &impl IsA<gtk::Widget>) {
     const LATER_MS: [u64; 5] = [0, 40, 120, 300, 800];
     fn attempt(widget: gtk::Widget, step: usize) {
