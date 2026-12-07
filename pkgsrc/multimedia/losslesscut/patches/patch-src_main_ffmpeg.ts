$NetBSD$

Use the installed LosslessCut layout on NetBSD.

--- src/main/ffmpeg.ts.orig
+++ src/main/ffmpeg.ts
@@ -55,6 +55,7 @@ function getFfPath(cmd: FfCommand) {
   const exeName = isWindows ? `${cmd}.exe` : cmd;
 
   if (customFfPath) return join(customFfPath, exeName);
+  if (platform === 'netbsd') return join(app.getAppPath(), '..', exeName);
 
   if (app.isPackaged) {
     return join(process.resourcesPath, exeName);
