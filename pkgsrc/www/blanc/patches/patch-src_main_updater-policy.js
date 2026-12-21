$NetBSD$

Use system packages for application updates on NetBSD.
Origin: EmberBSD contributors (AI-assisted).

--- src/main/updater-policy.js
+++ src/main/updater-policy.js
@@ -56,6 +56,7 @@
   isPackaged, env = process.env, platform = process.platform, isFlatpak = insideFlatpak,
   packageType = readPackageType(),
 } = {}) {
+  if (platform === 'netbsd') return disabled('system packages own application updates');
   if (!isPackaged) return disabled('development builds do not self-update');
   if (platform === 'linux' && (packageType === 'deb' || packageType === 'rpm')) {
     return { ...disabled("updates for this copy come from Blanc's package repository"), mode: 'linux-package' };
