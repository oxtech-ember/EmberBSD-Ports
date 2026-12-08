$NetBSD$

Preserve the previous EmberBSD plan exclusions before an existing rsync mirror is updated.

--- settings/kupsettings.cpp.orig
+++ settings/kupsettings.cpp
@@ -4,11 +4,73 @@
 
 #include "kupsettings.h"
 
-#include <utility>
+#include <KConfigGroup>
+
+#include <QDir>
+
+static void migratePlanExclusions(const KSharedConfigPtr &pConfig)
+{
+    KConfigGroup lSettings(pConfig, QStringLiteral("Kup settings"));
+    const auto lSchemaKey = QStringLiteral("Plan exclusion schema");
+    if (lSettings.readEntry(lSchemaKey, 0) >= 1) {
+        return;
+    }
+
+    const int lPlanCount = lSettings.readEntry(QStringLiteral("Number of backups"), 0);
+    if (lPlanCount > 0) {
+        const QStringList lDynamicKeys{
+            QStringLiteral("Exclude trash"),
+            QStringLiteral("Exclude app states"),
+            QStringLiteral("Exclude caches"),
+            QStringLiteral("Exclude encrypted folders"),
+            QStringLiteral("Exclude snapshots"),
+            QStringLiteral("Exclude containers"),
+            QStringLiteral("Exclude user flatpaks"),
+        };
+        const auto lHome = QDir::homePath();
+        const QStringList lOldDefaults{
+            lHome + QStringLiteral("/.cache"),
+            lHome + QStringLiteral("/.bup"),
+            lHome + QStringLiteral("/.thumbnails"),
+            lHome + QStringLiteral("/.local/share/Trash"),
+            lHome + QStringLiteral("/.local/share/baloo"),
+            lHome + QStringLiteral("/.local/share/TelegramDesktop/tdata/temp"),
+            lHome + QStringLiteral("/.config/Riot/Cache"),
+        };
+        for (int lPlanIndex = 0; lPlanIndex < lPlanCount; ++lPlanIndex) {
+            KConfigGroup lPlan(pConfig, QStringLiteral("Plan/%1").arg(lPlanIndex + 1));
+            // A plan with an explicit dynamic exclusion already uses the new settings.
+            bool lHasDynamicSettings = false;
+            for (const auto &lKey : lDynamicKeys) {
+                if (lPlan.hasKey(lKey)) {
+                    lHasDynamicSettings = true;
+                    break;
+                }
+            }
+            if (lHasDynamicSettings) {
+                continue;
+            }
+
+            // The previous EmberBSD release used only the static list. Preserve it
+            // before rsync runs with --delete-excluded.
+            const auto lPathsKey = QStringLiteral("Paths excluded");
+            if (!lPlan.hasKey(lPathsKey)) {
+                lPlan.writeEntry(lPathsKey, lOldDefaults);
+            }
+            for (const auto &lKey : lDynamicKeys) {
+                lPlan.writeEntry(lKey, false);
+            }
+        }
+    }
+
+    lSettings.writeEntry(lSchemaKey, 1);
+    pConfig->sync();
+}
 
 KupSettings::KupSettings(KSharedConfigPtr pConfig, QObject *pParent)
-    : KCoreConfigSkeleton(std::move(pConfig), pParent)
+    : KCoreConfigSkeleton(pConfig, pParent)
 {
+    migratePlanExclusions(pConfig);
     setCurrentGroup(QStringLiteral("Kup settings"));
     addItemBool(QStringLiteral("Backups enabled"), mBackupsEnabled);
     addItemInt(QStringLiteral("Number of backups"), mNumberOfPlans, 0);
