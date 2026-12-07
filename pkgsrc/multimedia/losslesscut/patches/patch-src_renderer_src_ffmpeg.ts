$NetBSD$

Decode FFmpeg output backed by resizable buffers.

--- src/renderer/src/ffmpeg.ts.orig
+++ src/renderer/src/ffmpeg.ts
@@ -16,6 +16,7 @@
 import mainApi from './mainApi';
 import { parseFfprobeDuration } from '../../common/util';
 
+const { TextDecoder: NodeTextDecoder } = window.require('node:util') as typeof import('node:util');
 const { ffmpeg } = window.require('@electron/remote').require('./index.js');
 
 const { renderWaveformPng, mapTimesToSegments, detectSceneChanges, captureFrames, captureFrameToFile, captureFrameToClipboard, getFfCommandLine, runFfmpegConcat, runFfmpegWithProgress, getDuration, abortFfmpegs, runFfmpeg, runFfprobe, getFfmpegPath, setCustomFfPath, checkFfExists } = ffmpeg;
@@ -40,14 +41,19 @@
   return new Blob([cloned], options);
 }
 
+// Electron IPC can return a view over a resizable buffer.
+export function decodeFfBytes(bytes: Uint8Array) {
+  return new NodeTextDecoder().decode(bytes);
+}
+
 export function logStdoutStderr({ stdout, stderr }: { stdout: Uint8Array, stderr: Uint8Array }) {
   if (stdout.length > 0) {
     console.log('%cSTDOUT:', 'color: green; font-weight: bold');
-    console.log(new TextDecoder().decode(stdout));
+    console.log(decodeFfBytes(stdout));
   }
   if (stderr.length > 0) {
     console.log('%cSTDERR:', 'color: blue; font-weight: bold');
-    console.log(new TextDecoder().decode(stderr));
+    console.log(decodeFfBytes(stderr));
   }
 }
 
@@ -82,7 +88,7 @@
   const intervalsArgs = from != null && to != null ? ['-read_intervals', `${from}%${to}`] : [];
   const { stdout } = await runFfprobe(['-v', 'error', ...intervalsArgs, '-show_packets', '-select_streams', String(streamIndex), '-show_entries', 'packet=pts_time,flags', '-of', 'json', filePath], { logCli: false });
   const createdAt = new Date();
-  const packetsFiltered: Frame[] = (JSON.parse(new TextDecoder().decode(stdout)).packets as { flags: string, pts_time: string }[])
+  const packetsFiltered: Frame[] = (JSON.parse(decodeFfBytes(stdout)).packets as { flags: string, pts_time: string }[])
     .map((p) => ({
       keyframe: p.flags[0] === 'K',
       time: parseFloat(p.pts_time),
@@ -336,7 +342,7 @@
     let decoded: string | undefined;
     try {
       // https://github.com/mifi/lossless-cut/issues/1342
-      decoded = new TextDecoder().decode(stdout);
+      decoded = decodeFfBytes(stdout);
       parsedJson = JSON.parse(decoded);
     } catch {
       console.log('ffprobe stdout:', decoded ?? stdout);
@@ -390,7 +396,7 @@
   ];
 
   const { stdout } = await runFfmpeg(args);
-  return new TextDecoder().decode(stdout);
+  return decodeFfBytes(stdout);
 }
 
 export async function extractSubtitleTrackToSegments(filePath: string, streamId: number) {
@@ -556,9 +562,9 @@
 
   // will throw if exit code != 0
   const { stderr: ffmpegStderr } = await runFfmpeg(['-f', 'lavfi', '-i', 'nullsrc=s=256x256:d=1', '-f', 'null', '-']);
-  console.log('FFmpeg startup check output:', new TextDecoder().decode(ffmpegStderr));
+  console.log('FFmpeg startup check output:', decodeFfBytes(ffmpegStderr));
   const { stdout: ffprobeStout } = await runFfprobe(['-v', '0', '-of', 'json', '-show_program_version']);
-  return ffprobeVersionSchema.parse(JSON.parse(new TextDecoder().decode(ffprobeStout)));
+  return ffprobeVersionSchema.parse(JSON.parse(decodeFfBytes(ffprobeStout)));
 }
 
 // https://superuser.com/questions/543589/information-about-ffmpeg-command-line-options
