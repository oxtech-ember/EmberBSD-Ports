$NetBSD$

Use the independent Ember Browser icon and retain upstream attribution.
Origin: EmberBSD contributors (AI-assisted).

--- src/main/app-identity.js
+++ src/main/app-identity.js
@@ -7,7 +7,7 @@
 // Blanc Player is this source built under its own identity (spec
 // docs/superpowers/specs/2026-11-29-blanc-player-identity-design.md);
 // build/player.config.cjs carries the same id.
-const APP_IDS = Object.freeze({ blanc: 'me.bnfy.bowser', player: 'me.bnfy.blanc.player' });
+const APP_IDS = Object.freeze({ blanc: 'org.emberbsd.browser', player: 'me.bnfy.blanc.player' });
 
 function appIdFor(flavor) {
   return flavor === 'blanc' ? APP_IDS.blanc : APP_IDS.player;
