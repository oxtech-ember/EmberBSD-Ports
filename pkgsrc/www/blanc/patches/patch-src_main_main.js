$NetBSD$

Ember Browser package identity, updater and isolated web application mode.
Keep the saved session when the recovery window closes without a choice.
Give a page in HTML fullscreen the whole window.
Origin: EmberBSD contributors (AI-assisted).

--- src/main/main.js
+++ src/main/main.js
@@ -1,4 +1,13 @@
 const { app, BrowserWindow, View, WebContentsView, session, ipcMain, Menu, nativeTheme, nativeImage, dialog, shell, net, powerMonitor, webContents, clipboard, utilityProcess, systemPreferences, desktopCapturer, screen, globalShortcut } = require('electron');
+const { parseWebAppArgs, initializeWebApp, sameWebApp, effectivePrivate, webAppMenuModel, fullPageLayout } = require('./webapp-mode');
+let webAppMode;
+let pendingWebAppLaunch = null;
+try { webAppMode = parseWebAppArgs(process.argv); }
+catch (error) { console.error('[webapp] invalid arguments:', error.message); app.exit(2); return; }
+if (webAppMode) {
+  // Chromium reads CHROME_DESKTOP before its native window is created.
+  initializeWebApp(app, require('fs'), process.env, webAppMode);
+}
 // Playwright's loader forces --password-store=basic before loading this entry.
 // Sync acceptance uses a real, unlocked CI keyring: select it before ready,
 // after that loader, without relaxing safeStorage's plaintext-fallback guard.
@@ -167,7 +176,10 @@
   requestNativeMediaAccess: nativeMediaAccess.request,
   nativeMediaAccessState: nativeMediaAccess.state,
 };
-const { setupAutoUpdater, checkForUpdatesManually } = require('./updater');
+const { setupAutoUpdater, checkForUpdatesManually: requestUpdateCheck } = process.platform === 'netbsd'
+  ? require('./netbsd-system-updater')
+  : require('./updater');
+const checkForUpdatesManually = () => requestUpdateCheck(mainI18n.t);
 const {
   sendLaunchPing,
   sendMahjongPlay,
@@ -352,7 +364,7 @@
   setWindowsAppUserModelId,
   windowsDevelopmentIconPath,
 } = require('./app-icon');
-const { shouldMigrateBowserData, isPlayer } = require('./flavor');
+const { isPlayer } = require('./flavor');
 // What exists in Blanc Player; in Blanc every check allows everything
 // (spec 2026-11-30-blanc-player-reduced-role).
 const playerSurface = require('./player-surface');
@@ -551,9 +563,12 @@
   loadStringsSource: (code) => fs.readFileSync(path.join(__dirname, `../renderer/pages/strings.${code}.js`), 'utf8'),
 });
 const ublockTestMode = acceptanceTestMode && process.env.BLANC_UBLOCK_TEST === '1';
-if (acceptanceTestMode) require('../../scripts/preflight-electron-runtime').verifyElectronRuntime({
-  root: app.getAppPath(), runningVersion: process.versions.electron,
-});
+if (acceptanceTestMode) {
+  const runtime = /^45\.(\d+)\.\d+$/.exec(process.versions.electron);
+  if (!runtime || Number(runtime[1]) < 5) {
+    throw new Error('Ember Browser requires system Electron >=45.5.0 and <46');
+  }
+}
 // Test-only: the most recent forced fill decision's resolution, so the
 // acceptance keyboard scenarios can assert WHICH verb a real keypress
 // produced. Written solely by showFillStatusForTest's continuation.
@@ -1544,23 +1559,11 @@
 // browser processes writing one profile's LevelDB/extension state
 // SIGSEGVs both (observed 2026-07-04, identical CrBrowserMain crashes in
 // dev and installed builds within seconds of each other).
-if (!app.isPackaged) {
+if (!app.isPackaged && !webAppMode) {
   app.setPath('userData', `${app.getPath('userData')}-Dev`);
 }
 
-// One-time migration for existing installs: userData's location is
-// derived from productName, so the Bowser -> Blanc rename would otherwise
-// start every existing user on an empty profile. Copy the old directory
-// forward exactly once, before anything (JsonStores, adblock cache,
-// single-instance lock) touches the new one.
-if (shouldMigrateBowserData({ isPackaged: app.isPackaged })) {
-  const oldUserDataDir = path.join(app.getPath('appData'), 'Bowser');
-  const newUserDataDir = app.getPath('userData');
-  if (!fs.existsSync(newUserDataDir) && fs.existsSync(oldUserDataDir)) {
-    fs.cpSync(oldUserDataDir, newUserDataDir, { recursive: true });
-  }
-}
-
+// The derivative uses its own profile and does not import other applications.
 // Snapshot whether this is a genuinely new Blanc profile before Chromium's
 // ready phase creates its own directories. settings.json is not sufficient:
 // old versions did not write it until a setting changed, while session.json
@@ -1600,6 +1603,17 @@
   }
   diagnostics.start();
   app.on('second-instance', (_e, commandLine) => {
+    if (webAppMode) {
+      let incoming; try { incoming = parseWebAppArgs(commandLine); } catch { return; }
+      if (!sameWebApp(webAppMode, incoming)) return;
+      const runtime = resolveExternalRuntime();
+      if (!runtime.window || runtime.window.isDestroyed() || !runtime.chromeReady) {
+        pendingWebAppLaunch = incoming;
+      } else {
+        notifyWebAppSecondLaunch(runtime, incoming);
+      }
+      return;
+    }
     const runtime = resolveExternalRuntime();
     withWindowRuntime(runtime, () => {
       const files = localHtmlPathsFromArgv(commandLine);
@@ -2243,6 +2257,72 @@
   // A link activation (routeInAppLink) never outlives its page.
   const id = wc.id;
   wc.once('destroyed', () => linkActivations.delete(id));
+});
+
+// Electron makes the window fullscreen for a page in HTML fullscreen. Resize
+// the page view too. Without this, it stays below the strip.
+const htmlFullscreenContents = new WeakSet();
+function pageIsFullscreen(runtime = rt()) {
+  const tab = tabs.get(runtime.activeTabId);
+  const wc = tab ? presentationContents(tab) : null;
+  return !!wc && htmlFullscreenContents.has(wc);
+}
+function endPageFullscreen(wc) {
+  wc.executeJavaScript('document.exitFullscreen().catch(() => {})', true).catch(() => {});
+}
+// On X11 the desktop can end native fullscreen, and Chromium does not notice:
+// the page stays in HTML fullscreen and isFullScreen() stays true. The window
+// size shows this. Bring the strip back in that case. The window covers the
+// display only some time after the page enters, so wait until it did.
+function noteNativeFullscreen(runtime) {
+  if (!pageIsFullscreen(runtime)) {
+    runtime.coveredDisplay = false;
+    return;
+  }
+  const bounds = runtime.window.getBounds();
+  const display = screen.getDisplayMatching(bounds).bounds;
+  if (bounds.width >= display.width - 2 && bounds.height >= display.height - 2) {
+    runtime.coveredDisplay = true;
+    return;
+  }
+  if (!runtime.coveredDisplay) return;
+  runtime.coveredDisplay = false;
+  const wc = presentationContents(tabs.get(runtime.activeTabId));
+  htmlFullscreenContents.delete(wc);
+  endPageFullscreen(wc);
+  if (runtime.window.isFullScreen()) runtime.window.setFullScreen(false);
+}
+app.on('web-contents-created', (_event, wc) => {
+  let owner = null;
+  const relayout = () => {
+    owner = windowRuntimes.runtimeForTab(tabIdByWebContentsId.get(wc.id)) ?? owner;
+    const runtime = owner;
+    if (!runtime?.window || runtime.window.isDestroyed()) return;
+    withWindowRuntime(runtime, () => {
+      restackAboveTabViews();
+      noteNativeFullscreen(runtime);
+      resizeActiveView();
+    });
+  };
+  wc.on('enter-html-full-screen', () => {
+    htmlFullscreenContents.add(wc);
+    relayout();
+  });
+  wc.on('leave-html-full-screen', () => {
+    htmlFullscreenContents.delete(wc);
+    relayout();
+  });
+  // A page that closes in fullscreen would leave the window fullscreen, and
+  // no command of the browser ends that.
+  wc.once('destroyed', () => {
+    if (!htmlFullscreenContents.delete(wc)) return;
+    // Not inside the native destructor.
+    setImmediate(() => {
+      const window = owner?.window;
+      if (isQuitting || owner?.closing || !window || window.isDestroyed()) return;
+      if (!pageIsFullscreen(owner) && window.isFullScreen()) window.setFullScreen(false);
+    });
+  });
 });
 
 function flushExternalUrls() {
@@ -3489,7 +3569,7 @@
  *  for a fresh profile while the test profile has completed first run. */
 let firstRunPendingForTest = false;
 function firstRunPending() {
-  return !settings.isFirstRunComplete() || firstRunPendingForTest;
+  return !webAppMode && (!settings.isFirstRunComplete() || firstRunPendingForTest);
 }
 
 /** Nothing is archived before this wall-clock time: launch, resume and a
@@ -3837,7 +3917,7 @@
 
 function currentChromeLayout(content = rt().window.getContentBounds()) {
   const { width, height } = content;
-  return calculateChromeLayout({
+  const layout = calculateChromeLayout({
     width,
     height,
     chromeHeight: stripCovered() ? islandAutoHideModule.coveredStripHeight(process.platform) : rt().chromeHeight,
@@ -3846,6 +3926,7 @@
     verticalTabsWidth: verticalTabsPreferredWidth,
     platform: chromePlatform(),
   });
+  return webAppMode || pageIsFullscreen() ? fullPageLayout(layout, width, height) : layout;
 }
 
 /* ---- Island proximity ---------------------------------------------------
@@ -3923,7 +4004,7 @@
 }
 
 function islandHoverEligible(runtime) {
-  if (!islandHoverOpen) return false;
+  if (!islandHoverOpen || pageIsFullscreen(runtime)) return false;
   return runtime.islandHoverCapable === true && !islandStripHidden(runtime) &&
     runtime.window && !runtime.window.isDestroyed() && runtime.window.isFocused() &&
     !runtime.overlayMode && !runtime.utilitySheetUrl && !runtime.glanceTabId &&
@@ -4295,7 +4376,7 @@
  * there, so the strip drops it while hidden. */
 function syncStripHidden(runtime = rt()) {
   if (!runtime.chromeReady || !runtime.window || runtime.window.isDestroyed()) return;
-  const hidden = stripCovered(runtime);
+  const hidden = stripCovered(runtime) || pageIsFullscreen(runtime);
   if (runtime.stripHiddenSent === hidden) return;
   runtime.stripHiddenSent = hidden;
   runtime.window.webContents.send('chrome:strip-hidden', hidden);
@@ -4645,6 +4726,7 @@
  * floating Island: restack when one does. Cheap when the order is right.
  */
 function keepIslandFloatOnTop(runtime = rt()) {
+  if (webAppMode) return;
   const window = runtime.window;
   if (!runtime.islandFloat || !window || window.isDestroyed()) return;
   const children = window.contentView.children;
@@ -4913,6 +4995,7 @@
 
 /** The drawn geometry of the visible split, or null. */
 function splitGeometry(layout = currentChromeLayout()) {
+  if (pageIsFullscreen()) return null;
   const split = visibleSplitOf();
   if (!split) return null;
   const focusedIndex = Math.max(0, split.tabIds.indexOf(rt().activeTabId));
@@ -5382,7 +5465,7 @@
 
 function currentTabBounds(tab) {
   const layout = currentChromeLayout();
-  const split = splitGeometry(layout);
+  const split = webAppMode ? null : splitGeometry(layout);
   if (split) {
     const index = split.split.tabIds.indexOf(tab?.id);
     return index >= 0 ? split.panes[index].content : layout.pageBounds;
@@ -7502,6 +7585,7 @@
 }
 
 function broadcastTabs() {
+  if (webAppMode && rt().window && !rt().window.isDestroyed()) buildWebAppMenu(rt());
   blockingProviders?.refresh();
   for (const [id, popup] of ublockPopups) {
     if (popup.runtime.activeTabId !== popup.tabId || popup.runtime.window?.isDestroyed()) closeUblockPopup(id);
@@ -7553,11 +7637,11 @@
   const card = glanceTab ? glanceCardGeometry(layout) : null;
   const cardView = liveGlanceCardView();
   // Mid-slide (auto-hide), page panes move toward their final bounds.
-  const slide = rt().islandSlide;
+  const slide = webAppMode || pageIsFullscreen() ? null : rt().islandSlide;
   const place = (bounds) => slide
     ? islandAutoHideModule.slidingBounds(bounds, { stripTop: layout.pageBounds.y, animatedTop: slide.top })
     : bounds;
-  const split = splitGeometry(layout);
+  const split = webAppMode ? null : splitGeometry(layout);
   if (split) {
     split.split.tabIds.forEach((id, index) => {
       const pane = tabs.get(id);
@@ -9769,6 +9853,7 @@
 });
 
 function createTab(url = newTabUrl(), { private: isPrivate = false, groupId = null, view = null, pinned = false, muted = false, restoreHistory = null, openerTabId = null, openedInBackground = false, asleep = false, title = null, favicon = null, customTitle = null, pinnedHomeUrl = null, lastViewedAt = null, adoptView = null, allowLocalFile = false, inheritsDocumentPolicy = false, httpReferrer = null, managedExtension = false } = {}) {
+  isPrivate = effectivePrivate(webAppMode, isPrivate);
   if (/^chrome-extension:/i.test(url) && (isPrivate || !managedExtension)) return null;
   // Official builds load a granted local HTML file; a DRM build keeps a
   // granted local-file record as an inert placeholder (src/main/inert-local-file.js).
@@ -10031,6 +10116,8 @@
  * overlay and the permission prompt.
  */
 function restackAboveTabViews() {
+  // Split View attaches the other panes after the active one.
+  if (pageIsFullscreen()) attachTabViewToWindow(tabs.get(rt().activeTabId));
   restackGlanceCard();
   const sheet = rt().utilitySheetUrl ? liveUtilitySheet() : null;
   if (sheet) rt().window.contentView.addChildView(sheet.view);
@@ -10082,6 +10169,10 @@
   const wc = liveContents(tab);
   if (!wc || tabs.get(tab.id) !== tab || windowRuntimes.runtimeForTab(tab.id) !== rt() ||
       !hasLiveWindow()) return false;
+  // A page that leaves the screen ends its fullscreen, also when it is kept
+  // for "reopen closed tab".
+  const onScreen = presentationContents(tab);
+  if (onScreen && htmlFullscreenContents.has(onScreen)) endPageFullscreen(onScreen);
   if (wc.isFocused()) rt().window.webContents.focus();
   setTabViewVisible(tab, false);
   if (retainManagedRoot && rootManagedExtensionView(tab)) return true;
@@ -12023,7 +12114,8 @@
     // killed the main process. closeTab (see its own `if (wc && ...)` guard)
     // already treats this as nullable; this path did not.
     const wc = liveContents(tab);
-    if (wc && lastMainFrameMethod.get(wc.id) !== 'POST') wc.reload();
+    // Cached subresources can bypass the updated blocking policy.
+    if (wc && lastMainFrameMethod.get(wc.id) !== 'POST') wc.reloadIgnoringCache();
   });
 }
 
@@ -13044,7 +13136,43 @@
   return withWindowRuntime(runtime, () => buildMenuForRuntime(runtime));
 }
 
+function buildWebAppMenu(runtime) {
+  const bound = fn => bindWindowRuntime(runtime, fn);
+  const active = () => tabs.get(runtime.activeTabId);
+  const rows = webAppMenuModel(runtime.tabOrder.map(id => {
+    const tab = tabs.get(id); return tab ? { id, title: tab.title, url: tab.url } : null;
+  }), runtime.activeTabId, mainI18n.t('tabImport.tab.untitled'));
+  const template = [
+    { label: mainI18n.t('webapp.menu.navigation'), submenu: [
+      { label: mainI18n.t('pill.back'), accelerator: 'Alt+Left', click: bound(() => { const n = liveContents(active())?.navigationHistory; if (n?.canGoBack()) n.goBack(); }) },
+      { label: mainI18n.t('pill.forward'), accelerator: 'Alt+Right', click: bound(() => { const n = liveContents(active())?.navigationHistory; if (n?.canGoForward()) n.goForward(); }) },
+      { label: mainI18n.t('menu.reload'), accelerator: 'CmdOrCtrl+R', click: bound(() => liveContents(active())?.reload()) },
+      { label: mainI18n.t('webapp.menu.address'), accelerator: 'CmdOrCtrl+L', click: bound(() => focusAddressBar()) },
+      { label: mainI18n.t('webapp.menu.openInBrowser'), click: bound(() => {
+        const url = liveContents(active())?.getURL() || '';
+        if (/^https?:\/\//i.test(url)) shell.openExternal(url).catch(error => console.error('[webapp] open in browser:', error.message));
+      }) },
+    ] },
+    { label: mainI18n.t('menu.tabs'), submenu: [
+      { label: mainI18n.t('tab.new'), accelerator: 'CmdOrCtrl+T', click: bound(() => {
+        const id = createTab(webAppMode.url, { private: webAppMode.private });
+        if (id) setActiveTab(id, { focusContent: true });
+      }) },
+      { type: 'separator' },
+      ...rows.map(row => ({ label: row.label, type: 'checkbox', checked: row.checked,
+        click: bound(() => setActiveTab(row.id, { focusContent: true })) })),
+    ] },
+  ];
+  const menu = Menu.buildFromTemplate(template);
+  Menu.setApplicationMenu(menu);
+  if (runtime.window && !runtime.window.isDestroyed()) {
+    runtime.window.setAutoHideMenuBar(false);
+    runtime.window.setMenu(menu);
+  }
+}
+
 function buildMenuForRuntime(runtime) {
+  if (webAppMode) return buildWebAppMenu(runtime);
   const isMac = process.platform === 'darwin';
   // On Windows/Linux native menus a lone "&" marks the next char as an Alt
   // mnemonic and is swallowed; a literal ampersand must be doubled. macOS
@@ -14176,10 +14304,22 @@
   return withWindowRuntime(runtime, () => createMainWindowForRuntime(runtime, options));
 }
 
+function notifyWebAppSecondLaunch(runtime, incoming) {
+  if (!runtime.window || runtime.window.isDestroyed()) { pendingWebAppLaunch = incoming; return; }
+  bringExternalWindowToFront(app, runtime.window);
+  if (incoming.url !== webAppMode.url) {
+    void dialog.showMessageBox(runtime.window, {
+      type: 'info', buttons: [mainI18n.t('dialog.ok')], defaultId: 0, noLink: true,
+      message: mainI18n.t('webapp.secondLaunch.message'),
+      detail: mainI18n.t('webapp.secondLaunch.detail'),
+    });
+  }
+}
+
 function profileWindowTitle(profile) {
   return profile?.id === DEFAULT_PROFILE_ID
-    ? 'Blanc'
-    : `${profile?.name ?? mainI18n.t('profile.unnamed')} — Blanc`;
+    ? 'Ember Browser'
+    : `${profile?.name ?? mainI18n.t('profile.unnamed')} — Ember Browser`;
 }
 
 // `inactive`: shown without taking focus (a background routed link, #1199).
@@ -14211,12 +14351,12 @@
     // opens small on the display under the pointer.
     ...(runtime.player ? playerWindowBounds(runtime.player.site)
       : runtime.mini ? miniWindowPlacement() : windowStatePersistenceOptions(runtime.id)),
-    title: isPlayer() ? playerWindowTitle(runtime) : profileWindowTitle(localProfile),
+    title: webAppMode ? webAppMode.name : (isPlayer() ? playerWindowTitle(runtime) : profileWindowTitle(localProfile)),
     // Blanc Player's startup window stays hidden until a handoff claims it
     // for a site (openPlayerSite).
     show: !inactive && !(isPlayer() && !runtime.player),
     backgroundColor: chromeBackgroundColor(),
-    frame: false,
+    frame: !!webAppMode,
     titleBarStyle: process.platform === 'darwin' ? 'hiddenInset' : 'default',
     ...(windowIcon ? { icon: windowIcon } : {}),
     webPreferences: {
@@ -14235,8 +14375,8 @@
   // native window title bound to profile identity across loads and reloads.
   newWindow.on('page-title-updated', bindWindowRuntime(runtime, (event) => {
     event.preventDefault();
-    newWindow.setTitle(isPlayer() ? playerWindowTitle(runtime)
-      : profileWindowTitle(localProfiles.getLocalProfile(runtime.profileId)));
+    newWindow.setTitle(webAppMode ? webAppMode.name : (isPlayer() ? playerWindowTitle(runtime)
+      : profileWindowTitle(localProfiles.getLocalProfile(runtime.profileId))));
   }));
   if (runtime.player) watchPlayerWindowBounds(runtime);
   // The strip's own 68px band. Its document IS the window, so no offset.
@@ -14266,6 +14406,7 @@
   createOverlay();
   rt().window.on('resize', bindWindowRuntime(runtime, () => {
     hidePillTooltip(runtime);
+    noteNativeFullscreen(runtime);
     resizeActiveView();
     scheduleSampleTint(tabs.get(runtime.activeTabId));
   }));
@@ -14335,6 +14476,11 @@
     // window from a newer Blanc version on screen.
     beforeWindowClose: (effect) => {
       if (sessionReadOnly || effect === 'dock' || effect === 'mini') return { ok: true };
+      // Before a recovery choice the open windows are not the session. Saving
+      // them here would replace the saved tabs with the disposable recovery tab.
+      if (runtime.id === RECOVERY_WINDOW_ID
+        || (!webAppMode && sessionPersistenceSuspended
+          && diagnostics.sessionRecoveryPending())) return { ok: true };
       if (effect === 'quit') {
         const result = checkpointWorkspaceSession(runtime);
         if (result.ok) sessionHeldForQuit = true;
@@ -14468,6 +14614,10 @@
     runtime,
     () => {
       runtime.chromeReady = true;
+      if (webAppMode && pendingWebAppLaunch) {
+        const incoming = pendingWebAppLaunch; pendingWebAppLaunch = null;
+        notifyWebAppSecondLaunch(runtime, incoming);
+      }
       dockReopenLifecycle.onChromeReady();
       syncStripHidden(runtime);
     }
@@ -16892,7 +17042,7 @@
       // Start Page follows a change made in another window at once.
       widgets: pageWidgets(settings.getNewtabWidgets()),
       privacy: {
-        required: !settings.isFirstRunComplete(),
+        required: !webAppMode && !settings.isFirstRunComplete(),
         searchSuggestions: current.searchSuggestions,
         usagePing: current.usagePing,
       },
@@ -18365,12 +18515,13 @@
   recaseSavedGroupNamesOnce();
   // Blanc Player restores nothing and never writes session.json (spec
   // 2026-11-30-blanc-player-reduced-role): its windows come from handoffs.
-  const { windows, activeWindowId, readOnly } = loadWorkspace(isPlayer() ? {} : ensureSessionStore().data);
+  const { windows: storedWindows, activeWindowId, readOnly } = loadWorkspace(isPlayer() ? {} : ensureSessionStore().data);
+  const windows = webAppMode ? [] : storedWindows;
   sessionReadOnly = isPlayer() || readOnly;
   const pendingProfileIds = new Set(profileDeletions.pendingProfileDeletions());
   // Read the crash ledger once, before either recovery branch can resolve it.
   // A clean launch returns pinned tabs home; recovery keeps their last pages.
-  const cleanStart = !diagnostics.sessionRecoveryPending();
+  const cleanStart = !!webAppMode || !diagnostics.sessionRecoveryPending();
   const savedWindows = windows
     .filter((saved) => !pendingProfileIds.has(saved.profileId))
     .map((saved) => {
@@ -18464,7 +18615,7 @@
       runtime.groups = savedWorkspace ? saved.groups : [];
       runtime.closedSlot = savedWorkspace ? clampClosedSlot(saved.closedSlot, saved.groups.length) : 0;
       runtime.closedSlotIds = runtime.groups.map((group) => group.id);
-      startupTabIds.set(runtime.id, createTab(NEW_TAB_URL));
+      startupTabIds.set(runtime.id, createTab(NEW_TAB_URL, { private: !!webAppMode?.private }));
     });
     startupRuntimes.push(runtime);
     if (savedWorkspace) {
@@ -18509,7 +18660,7 @@
   if (recoveryRequired) {
     createStartupRuntime(recoveryHostWindow(), { savedWorkspace: false });
   } else {
-    for (const saved of orderedSavedWindows()) createStartupRuntime(saved);
+    for (const saved of orderedSavedWindows()) createStartupRuntime(saved, { savedWorkspace: !webAppMode });
   }
   focusedRuntime = recoveryRequired
     ? startupRuntimes[0]
@@ -18727,9 +18878,19 @@
 
     // Cold-start URL handoff waits until the blocker decision and session
     // restore are both complete.
-    openExternalUrls(urlsFromArgv(process.argv.slice(1)));
-    openLocalHtmlFiles(localHtmlPathsFromArgv(process.argv.slice(1)));
-    if (!isPlayer()) pendingTabHandoffUrls.push(...tabImportUrlsFromArgv(process.argv.slice(1)));
+    if (webAppMode) {
+      withWindowRuntime(focusedRuntime, () => {
+        const previous = startupTabIds.get(focusedRuntime.id);
+        const id = createTab(webAppMode.url, { private: webAppMode.private });
+        if (!id) throw new Error('cannot create webapp tab');
+        setActiveTab(id, { focusContent: true });
+        if (previous && previous !== id && tabs.has(previous)) closeTab(previous, { selectReplacement: false });
+      });
+    } else {
+      openExternalUrls(urlsFromArgv(process.argv.slice(1)));
+      openLocalHtmlFiles(localHtmlPathsFromArgv(process.argv.slice(1)));
+      if (!isPlayer()) pendingTabHandoffUrls.push(...tabImportUrlsFromArgv(process.argv.slice(1)));
+    }
     externalUrlsFlushable = true;
     if (isPlayer()) {
       if (playerPendingUrls.length) flushPlayerUrls();
@@ -18739,8 +18900,10 @@
     tabHandoffsFlushable = true;
     withWindowRuntime(focusedRuntime, flushTabHandoffs);
     maybeSendLaunchPing();
-    scheduleDefaultBrowserReminder();
-    maybeOpenWhatsNew().catch(() => {});
+    if (!webAppMode) {
+      scheduleDefaultBrowserReminder();
+      maybeOpenWhatsNew().catch(() => {});
+    }
 
     // Patron subscription revalidation — off the critical path, after the
     // navigation gate is released and session restore is done. The model's
