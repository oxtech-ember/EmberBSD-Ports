$NetBSD$

Use the independent Ember Browser icon and retain upstream attribution.
Origin: EmberBSD contributors (AI-assisted).

--- src/renderer/pages/mahjong.js
+++ src/renderer/pages/mahjong.js
@@ -162,7 +162,7 @@
 
 function dragonFace(id, variant = 'motif') {
   const name = id === 'c' ? 'dragonRed' : id === 'f' ? 'dragonGreen' : 'dragonWhite';
-  if (variant !== 'seal') return tileImage(name);
+  if (variant !== 'seal' && id !== 'p') return tileImage(name);
   const group = el('g', {});
   group.append(tileImage('blank'), faceImage(DRAGON_SEAL_ART[id], 22, 29, 36, 36));
   return group;
@@ -208,7 +208,7 @@
     const motif = t('mahjong.tile.motif.seal');
     if (id === 'c') return seal ? t('mahjong.tile.dragonRed', { motif }) : t('mahjong.tile.dragonRedPlain');
     if (id === 'f') return seal ? t('mahjong.tile.dragonGreen', { motif }) : t('mahjong.tile.dragonGreenPlain');
-    return t('mahjong.tile.dragonWhite', { motif: seal ? motif : t('mahjong.tile.motif.blancMark') });
+    return t('mahjong.tile.dragonWhite', { motif: motif });
   }
   if (family === 'flower') return t('mahjong.tile.flower');
   return t('mahjong.tile.season');
