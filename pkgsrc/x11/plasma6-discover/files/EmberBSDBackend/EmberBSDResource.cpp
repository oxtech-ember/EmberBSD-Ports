/*
 * SPDX-License-Identifier: GPL-2.0-only OR GPL-3.0-only OR LicenseRef-KDE-Accepted-GPL
 * SPDX-FileCopyrightText: 2026 EmberBSD contributors
 */

#include "EmberBSDResource.h"

#include <KConfigGroup>
#include <KDesktopFile>
#include <KLocalizedString>
#include <QFileInfo>
#include <QJsonArray>
#include <QLocale>
#include <QProcess>
#include <utility>

namespace {
QString canonicalInside(const QString &prefix, const QString &path)
{
    const QString root = QFileInfo(prefix).canonicalFilePath();
    const QFileInfo info(path);
    const QString canonical = info.canonicalFilePath();
    if (root.isEmpty() || canonical.isEmpty() || !info.isFile())
        return {};
    if (canonical != root && !canonical.startsWith(root + QLatin1Char('/')))
        return {};
    return canonical;
}

// Signed catalog rows carry PKGPATH, PKGNAME and catalog_role. A missing
// desktop file is not enough: libraries, the Plasma SDK and the Wayland
// scanner also have none. These names are that signed identity.
const QStringList plasmaLibraryOrSdk = {
    QStringLiteral("plasma6-kdecoration"),
    QStringLiteral("plasma6-kpipewire"),
    QStringLiteral("plasma6-kwayland"),
    QStringLiteral("plasma6-kwin-qtwaylandscanner"),
    QStringLiteral("plasma6-layer-shell-qt"),
    QStringLiteral("plasma6-plasma-activities"),
    QStringLiteral("plasma6-plasma-activities-stats"),
    QStringLiteral("plasma6-plasma-sdk"),
    QStringLiteral("plasma6-plasma5support"),
    QStringLiteral("plasma6-qqc2-breeze-style"),
    QStringLiteral("plasma6-union"),
};

bool isPlasmaComponent(const QString &base, const QString &catalogRole)
{
    if (catalogRole == QLatin1String("library") || catalogRole == QLatin1String("desktop"))
        return false;
    if (!base.startsWith(QLatin1String("plasma6-")) || base.startsWith(QLatin1String("plasma6-lib")))
        return false;
    return !plasmaLibraryOrSdk.contains(base);
}

QString localizedValue(const QJsonObject &values)
{
    const QStringList languages = QLocale().uiLanguages();
    for (QString language : languages) {
        language.replace(QLatin1Char('-'), QLatin1Char('_'));
        const QString exact = values.value(language).toString();
        if (!exact.isEmpty())
            return exact;
        const QString base = values.value(language.section(QLatin1Char('_'), 0, 0)).toString();
        if (!base.isEmpty())
            return base;
    }
    return values.value(QStringLiteral("C")).toString();
}

QString desktopDescription(const QString &path, const QString &catalogComment)
{
    const KDesktopFile file(path);
    const KConfigGroup group = file.desktopGroup();
    const QString comment = file.readComment();
    if (!comment.isEmpty() && comment != group.readEntryUntranslated("Comment"))
        return comment;
    const QString genericName = file.readGenericName();
    if (!genericName.isEmpty() && genericName != group.readEntryUntranslated("GenericName"))
        return genericName;
    if (!catalogComment.isEmpty())
        return catalogComment;
    return comment.isEmpty() ? genericName : comment;
}
}

EmberBSDResource::EmberBSDResource(const QJsonObject &package, const QJsonObject &desktop, const QString &releaseId, AbstractResourcesBackend *parent)
    : AbstractResource(parent)
    , m_packageId(package.value(QStringLiteral("base")).toString())
    , m_root(package.value(QStringLiteral("root")).toString())
    , m_catalog{
        .repository = package.value(QStringLiteral("repository")).toString(),
        .version = package.value(QStringLiteral("version")).toString(),
        .role = package.value(QStringLiteral("catalog_role")).toString(package.value(QStringLiteral("role")).toString()),
        .action = package.value(QStringLiteral("action")).toString(),
        .installedPackage = package.value(QStringLiteral("installed_pkgname")).toString(),
        .releaseId = releaseId,
        .prefix = package.value(QStringLiteral("prefix")).toString(),
        .size = static_cast<quint64>(package.value(QStringLiteral("size")).toDouble()),
    }
{
    if (m_catalog.action == QLatin1String("upgrade") || m_catalog.action == QLatin1String("installed") || m_catalog.action == QLatin1String("installed-newer") || m_catalog.action == QLatin1String("version-uncompared"))
        m_catalog.state = Installed;

    if (!desktop.isEmpty()) {
        const QString relative = desktop.value(QStringLiteral("file")).toString();
        const QString desktopPath = canonicalInside(m_catalog.prefix, m_catalog.prefix + QLatin1Char('/') + relative);
        const bool desktopLocation = !relative.contains(QLatin1String("..")) && relative.startsWith(QLatin1String("share/applications/")) && relative.endsWith(QLatin1String(".desktop"))
            && desktopPath.startsWith(QFileInfo(m_catalog.prefix).canonicalFilePath() + QStringLiteral("/share/applications/"));
        QStringList exec;
        const QJsonArray argv = desktop.value(QStringLiteral("exec")).toArray();
        for (const QJsonValue &value : argv) {
            const QString arg = value.toString();
            if (arg.isEmpty() || arg.contains(QLatin1Char('\n')) || arg.contains(QChar::Null)) {
                exec.clear();
                break;
            }
            exec.append(arg);
        }
        QString program;
        if (!exec.isEmpty())
            program = canonicalInside(m_catalog.prefix, exec.first());
        const QString name = localizedValue(desktop.value(QStringLiteral("names")).toObject());
        const QString fallbackName = desktop.value(QStringLiteral("name")).toString();
        if (desktopLocation && !program.isEmpty() && QFileInfo(program).isExecutable() && !(name.isEmpty() && fallbackName.isEmpty())) {
            exec[0] = program;
            m_desktop = true;
            m_catalog.role = QStringLiteral("desktop");
            m_desktopId = desktop.value(QStringLiteral("id")).toString();
            if (m_desktopId.isEmpty())
                m_desktopId = QFileInfo(relative).completeBaseName();
            m_catalog.name = name.isEmpty() ? fallbackName : name;
            m_catalog.comment = desktopDescription(desktopPath, desktop.value(QStringLiteral("comment")).toString());
            m_catalog.desktopFile = relative;
            m_catalog.desktopPackage = desktop.value(QStringLiteral("pkgname")).toString();
            m_catalog.exec = exec;
            const QString icon = desktop.value(QStringLiteral("icon")).toString();
            if (icon.contains(QLatin1Char('/')))
                m_catalog.icon = canonicalInside(m_catalog.prefix, icon);
            else if (!icon.isEmpty() && !icon.contains(QLatin1String("..")))
                m_catalog.icon = icon;
            for (const QJsonValue &category : desktop.value(QStringLiteral("categories")).toArray()) {
                const QString text = category.toString();
                if (!text.isEmpty() && !text.contains(QLatin1Char('/')) && !text.contains(QLatin1Char('\n')))
                    m_catalog.categories.append(text);
            }
        }
    }
    const QString catalogRole = package.value(QStringLiteral("catalog_role")).toString(package.value(QStringLiteral("role")).toString());
    m_catalog.component = !m_desktop && isPlasmaComponent(m_packageId, catalogRole);
}

QString EmberBSDResource::packageName() const
{
    return m_packageId;
}

QString EmberBSDResource::name() const
{
    return m_desktop ? m_catalog.name : m_packageId;
}

QString EmberBSDResource::comment()
{
    if (m_desktop && !m_catalog.comment.isEmpty())
        return m_catalog.comment;
    return m_root;
}

QString EmberBSDResource::longDescription()
{
    if (m_desktop) {
        return i18n("Desktop file %1 from installed package %2, catalog root %3, signed current %4. The name and icon come from that file. The signed catalog records the package only.",
                    m_catalog.desktopFile,
                    m_catalog.desktopPackage,
                    m_root,
                    m_catalog.releaseId);
    }
    if (m_catalog.component) {
        return i18n("Plasma component %1 from signed catalog %2, root %3. No standalone desktop launcher is recorded. Install uses the signed package. Remove stays unavailable.",
                    m_catalog.version,
                    m_catalog.releaseId,
                    m_root);
    }
    return i18n("Signed package %1 from %2. Catalog root %3. This is not a desktop application.", m_catalog.version, m_catalog.releaseId, m_root);
}

QString EmberBSDResource::appstreamId() const
{
    return m_desktop ? m_desktopId : QStringLiteral("package:") + m_packageId;
}

QVariant EmberBSDResource::icon() const
{
    return m_catalog.icon.isEmpty() ? QStringLiteral("package-x-generic") : m_catalog.icon;
}

AbstractResource::Type EmberBSDResource::type() const
{
    if (m_desktop)
        return Application;
    if (m_catalog.role == QLatin1String("library"))
        return System;
    return ApplicationSupport;
}

QString EmberBSDResource::sourceIcon() const
{
    return QStringLiteral("package-x-generic");
}

QDate EmberBSDResource::releaseDate() const
{
    return {};
}

void EmberBSDResource::fetchChangelog()
{
}

bool EmberBSDResource::canExecute() const
{
    return m_desktop && !m_catalog.exec.isEmpty() && (m_catalog.state == Installed || m_catalog.state == Upgradeable);
}

void EmberBSDResource::invokeApplication() const
{
    if (!canExecute())
        return;
    QProcess::startDetached(m_catalog.exec.first(), m_catalog.exec.mid(1));
}

AbstractResource::State EmberBSDResource::state()
{
    return m_catalog.state;
}

bool EmberBSDResource::hasCategory(const QString &category) const
{
    if (category == QLatin1String("packages"))
        return true;
    if (category == QLatin1String("components"))
        return m_catalog.component;
    if (!m_desktop)
        return false;
    if (category == QLatin1String("desktop") || category == QLatin1String("applications"))
        return true;
    return m_catalog.categories.contains(category);
}

bool EmberBSDResource::isRemovable() const
{
    return false;
}

QString EmberBSDResource::installedVersion() const
{
    const int split = m_catalog.installedPackage.lastIndexOf(QLatin1Char('-'));
    return split > 0 ? m_catalog.installedPackage.mid(split + 1) : QString();
}

QString EmberBSDResource::availableVersion() const
{
    return m_catalog.version;
}

QString EmberBSDResource::origin() const
{
    return m_catalog.repository;
}

QString EmberBSDResource::section()
{
    return m_root.section(QLatin1Char('/'), 0, 0);
}

quint64 EmberBSDResource::size()
{
    return m_catalog.size;
}

QString EmberBSDResource::author() const
{
    return QString();
}

QList<PackageState> EmberBSDResource::addonsInformation()
{
    return {};
}

QJsonArray EmberBSDResource::licenses()
{
    return {};
}

QUrl EmberBSDResource::homepage()
{
    return {};
}

QUrl EmberBSDResource::url() const
{
    return QUrl(QStringLiteral("appstream://") + appstreamId());
}

bool EmberBSDResource::isDesktop() const
{
    return m_desktop;
}

bool EmberBSDResource::isComponent() const
{
    return m_catalog.component;
}

QString EmberBSDResource::packageRoot() const
{
    return m_root;
}

QString EmberBSDResource::catalogAction() const
{
    return m_catalog.action;
}

bool EmberBSDResource::matchesText(const QString &text) const
{
    const QString note = (m_desktop && !m_catalog.comment.isEmpty()) ? m_catalog.comment : m_root;
    return name().contains(text, Qt::CaseInsensitive) || packageName().contains(text, Qt::CaseInsensitive) || note.contains(text, Qt::CaseInsensitive)
        || appstreamId().contains(text, Qt::CaseInsensitive);
}

QStringList EmberBSDResource::catalogKey() const
{
    return {m_root, m_packageId, m_desktopId};
}

void EmberBSDResource::updateFrom(EmberBSDResource &replacement)
{
    const Metadata previous = std::exchange(m_catalog, std::move(replacement.m_catalog));
    if (previous.state != m_catalog.state || previous.action != m_catalog.action) {
        // AbstractResource forwards stateChanged to versionsChanged and sizeChanged.
        Q_EMIT stateChanged();
    } else {
        if (previous.version != m_catalog.version || previous.installedPackage != m_catalog.installedPackage)
            Q_EMIT versionsChanged();
        if (previous.size != m_catalog.size)
            Q_EMIT sizeChanged();
    }
    if (previous.icon != m_catalog.icon)
        Q_EMIT iconChanged();
    if (previous.version != m_catalog.version || previous.releaseId != m_catalog.releaseId
        || previous.desktopFile != m_catalog.desktopFile || previous.desktopPackage != m_catalog.desktopPackage
        || previous.component != m_catalog.component)
        Q_EMIT longDescriptionChanged();
    if (previous.name != m_catalog.name || previous.comment != m_catalog.comment
        || previous.repository != m_catalog.repository || previous.role != m_catalog.role
        || previous.exec != m_catalog.exec || previous.state != m_catalog.state)
        Q_EMIT metadataChanged();
}

void EmberBSDResource::invalidate()
{
    m_catalog.action.clear();
    m_catalog.exec.clear();
    m_catalog.state = Broken;
    Q_EMIT stateChanged();
    Q_EMIT metadataChanged();
}
