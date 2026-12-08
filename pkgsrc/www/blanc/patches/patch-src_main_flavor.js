$NetBSD$

Keep the independent Ember Browser identity and artwork.
Origin: EmberBSD contributors (AI-assisted).

--- src/main/flavor.js
+++ src/main/flavor.js
@@ -21,9 +21,10 @@
 
 function flavorOf(packageJson, { testFlavor = null } = {}) {
   if (testFlavor === 'player') return 'player';
-  const official = packageJson?.productName === OFFICIAL_APP_NAME
+  const emberBrowser = packageJson?.name === 'ember-browser' && packageJson.productName === 'Ember Browser';
+  const browser = (packageJson?.productName === OFFICIAL_APP_NAME || emberBrowser)
     && (packageJson.blancFlavor === undefined || packageJson.blancFlavor === 'blanc');
-  return official ? 'blanc' : 'player';
+  return browser ? 'blanc' : 'player';
 }
 
 const FLAVOR = flavorOf(pkg, {
@@ -37,7 +38,7 @@
 // The one-time Bowser -> Blanc data copy belongs to Blanc alone: Player's
 // data folder starts empty and never takes another app's data.
 function shouldMigrateBowserData({ isPackaged, flavor = FLAVOR }) {
-  return Boolean(isPackaged) && !isPlayer(flavor);
+  return pkg.productName === OFFICIAL_APP_NAME && Boolean(isPackaged) && !isPlayer(flavor);
 }
 
 module.exports = { OFFICIAL_APP_NAME, FLAVOR, flavorOf, testFlavorFromEnv, isPlayer, shouldMigrateBowserData };
