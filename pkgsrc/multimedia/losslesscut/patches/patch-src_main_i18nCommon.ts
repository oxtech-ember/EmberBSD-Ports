$NetBSD$

Use the installed LosslessCut layout on NetBSD.

--- src/main/i18nCommon.ts.orig
+++ src/main/i18nCommon.ts
@@ -16,6 +16,7 @@ export function setCustomLocalesPath(p: string) {
 
 function getLangPath(subPath: string) {
   if (customLocalesPath != null) return join(customLocalesPath, subPath);
+  if (process.platform === 'netbsd') return join(app.getAppPath(), 'locales', subPath);
   if (app.isPackaged) return join(process.resourcesPath, 'locales', subPath);
   return join('locales', subPath);
 }
