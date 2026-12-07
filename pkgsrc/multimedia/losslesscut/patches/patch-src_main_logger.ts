$NetBSD$

Use the installed LosslessCut layout on NetBSD.

--- src/main/logger.ts.orig
+++ src/main/logger.ts
@@ -28,7 +28,7 @@ const createLogger = () => winston.createLogger({
   ),
 });
 
-const logDirPath = app.isPackaged ? app.getPath('userData') : '.';
+const logDirPath = app.isPackaged || process.platform === 'netbsd' ? app.getPath('userData') : '.';
 export const logFilePath = join(logDirPath, 'app.log');
 
 const logger = createLogger();
