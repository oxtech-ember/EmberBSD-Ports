/*
 * SPDX-License-Identifier: GPL-2.0-only OR GPL-3.0-only OR LicenseRef-KDE-Accepted-GPL
 * SPDX-FileCopyrightText: 2026 EmberBSD contributors
 *
 * The native client reads the signed catalog as the desktop user.
 * A privileged install receives one root and the exact selected package name.
 *
 * A search that arrives before the catalog stays open. It is completed with
 * the real resources, or with the real error, when the client finishes.
 * An empty result is not emitted before that attempt.
 */

#include "EmberBSDBackend.h"
#include "EmberBSDResource.h"

#include <resources/AbstractResource.h>
#include <resources/StandardBackendUpdater.h>
#include <Transaction/Transaction.h>

#include <KLocalizedString>
#include <QHash>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QPointer>
#include <QProcess>
#include <QRegularExpression>
#include <QSet>
#include <QTimer>
#include <utility>

DISCOVER_BACKEND_PLUGIN(EmberBSDBackend)

namespace {
constexpr int catalogTimeoutMs = 180000;
constexpr int catalogSettleMs = 250;
const QString client = QStringLiteral("/usr/sbin/ember-update");
}

class RefusedTransaction : public Transaction
{
public:
    RefusedTransaction(AbstractResource *app, Role role)
        : Transaction(app, role, {}, true)
    {
        setStatus(DoneWithErrorStatus);
    }
    void cancel() override
    {
    }
    QString name() const override
    {
        return i18n("Unavailable");
    }
};

class SystemUpdateResource final : public EmberBSDResource
{
public:
    SystemUpdateResource(EmberBSDBackend *backend, const EmberUpdateState &state)
        : EmberBSDResource({{QStringLiteral("base"), QStringLiteral("emberbsd-system-update")}}, {}, {}, backend)
        , m_state(state)
        , m_backend(backend)
    {
    }

    State state() override { return m_state.canApply() ? Upgradeable : Installed; }
    Type type() const override { return System; }
    QString origin() const override { return QStringLiteral("EmberBSD"); }
    QString name() const override { return i18n("EmberBSD system update"); }
    QVariant icon() const override { return QStringLiteral("system-software-update"); }
    QString comment() override { return m_backend->emberUpdateStatus(); }
    QString longDescription() override { return m_state.description(true).toHtmlEscaped().replace(QLatin1Char('\n'), QStringLiteral("<br/>")); }
    void fetchChangelog() override { Q_EMIT changelogFetched(longDescription()); }

private:
    const EmberUpdateState &m_state;
    EmberBSDBackend *const m_backend;
};

EmberBSDBackend::EmberBSDBackend(QObject *parent)
    : AbstractResourcesBackend(parent)
    , m_systemResource(new SystemUpdateResource(this, m_updateState))
    , m_updater(new StandardBackendUpdater(this))
{
    auto update = [this] {
        m_updater->setNeedsReboot(m_updateState.needsReboot());
        Q_EMIT emberUpdateStatusChanged();
        Q_EMIT m_systemResource->stateChanged();
        refreshCatalogState();
    };
    connect(&m_updateState, &EmberUpdateState::changed, this, update);
    connect(m_updater, &StandardBackendUpdater::updatesCountChanged, this, &EmberBSDBackend::updatesCountChanged);
    m_updater->setNeedsReboot(m_updateState.needsReboot());
    refreshCatalogState();
    connect(&m_packageInventory, &QFileSystemWatcher::directoryChanged, this, &EmberBSDBackend::requestCatalogReload);
    m_packageInventory.addPath(QStringLiteral("/usr/pkg/pkgdb"));
    m_catalogReloadTimer.setSingleShot(true);
    connect(&m_catalogReloadTimer, &QTimer::timeout, this, &EmberBSDBackend::reload);
    // Populate the updater without advertising a change to the storefront.
    QTimer::singleShot(0, m_updater, &StandardBackendUpdater::cleanup);
}

QStringList EmberBSDBackend::emberStagedPackages() const
{
    QStringList packages;
    if (m_updateState.needsReboot()) {
        const auto available = m_updateState.value().value(QStringLiteral("available")).toObject();
        for (const auto &pkg : available.value(QStringLiteral("packages")).toArray())
            packages << pkg.toString();
    }
    return packages;
}

QString EmberBSDBackend::emberUpdateStatus() const
{
    return m_updateState.description();
}

bool EmberBSDBackend::isValid() const
{
    return true;
}

void EmberBSDBackend::refreshCatalogState()
{
    const auto state = m_updateState.value();
    const auto status = state.value(QStringLiteral("status")).toString();
    const auto checked = state.value(QStringLiteral("checked_at"));
    if (status == QLatin1String("checking") || status == QLatin1String("preparing"))
        return;
    if (checked.isDouble()) {
        const QJsonObject catalogState{
            {QStringLiteral("checked_at"), checked},
            {QStringLiteral("release_id"), state.value(QStringLiteral("release_id"))},
            {QStringLiteral("packages"), state.value(QStringLiteral("available")).toObject().value(QStringLiteral("packages"))},
        };
        if (m_catalogState != catalogState) {
            m_catalogState = catalogState;
            requestCatalogReload();
        }
    }
    scheduleCatalogReload();
}

void EmberBSDBackend::requestCatalogReload()
{
    // The first storefront search will read the current catalogue.
    if (!m_ready && !m_process)
        return;
    m_catalogReloadPending = true;
    scheduleCatalogReload();
}

void EmberBSDBackend::scheduleCatalogReload()
{
    if (m_catalogReloadPending && !m_process && !catalogUpdateBusy() && !m_catalogReloadTimer.isActive())
        m_catalogReloadTimer.start(catalogSettleMs);
}

bool EmberBSDBackend::catalogUpdateBusy() const
{
    const auto status = m_updateState.value().value(QStringLiteral("status")).toString();
    return m_installing || status == QLatin1String("checking") || status == QLatin1String("preparing");
}

void EmberBSDBackend::reload()
{
    if (m_process || m_catalogReloadTimer.isActive())
        return;
    if (catalogUpdateBusy()) {
        // Finish an initial search without waiting for the package installer.
        // When the update ends the open search gets the confirmed catalog.
        m_catalogReloadPending = true;
        m_ready = true;
        completePending();
        Q_EMIT contentsChanged();
        return;
    }

    m_catalogReloadPending = false;
    auto *process = new QProcess(this);
    m_process = process;
    m_ready = false;
    m_error.clear();
    Q_EMIT fetchingUpdatesProgressChanged();

    enum class CatalogResult { Success, ReadFailed, FailedToStart, TimedOut };
    auto complete = [this, process](CatalogResult result, const QString &failure = {}, const QByteArray &details = {}) {
        if (m_process != process)
            return;
        // State and pkgdb notifications can arrive after the reader exits.
        m_updateState.refresh();
        m_process = nullptr;
        if (result == CatalogResult::TimedOut)
            process->kill();
        const bool stale = m_catalogReloadPending || catalogUpdateBusy();
        const bool retry = result == CatalogResult::ReadFailed && !m_catalogRetried;
        if (result != CatalogResult::FailedToStart && (stale || retry)) {
            if (result == CatalogResult::ReadFailed)
                m_catalogRetried = true;
            m_catalogReloadPending = true;
            if (catalogUpdateBusy() && m_resources.isEmpty())
                reload();
            else
                scheduleCatalogReload();
            return;
        }
        m_catalogRetried = false;
        m_catalogReloadPending = false;
        applyCatalog(process->readAllStandardOutput(), failure, details);
    };
    connect(process, &QProcess::finished, this, [process, complete](int code, QProcess::ExitStatus status) {
        process->deleteLater();
        const bool ok = status == QProcess::NormalExit && code == 0;
        if (ok)
            complete(CatalogResult::Success);
        else
            complete(CatalogResult::ReadFailed, i18n("The signed catalog client failed."), process->readAllStandardError());
    });
    connect(process, &QProcess::errorOccurred, this, [process, complete](QProcess::ProcessError error) {
        if (error == QProcess::FailedToStart) {
            process->deleteLater();
            complete(CatalogResult::FailedToStart, i18n("The signed catalog client could not start."), process->errorString().toUtf8());
        }
    });
    // The finished signal reaps a reader stopped at its deadline.
    QTimer::singleShot(catalogTimeoutMs, process, [complete] {
        complete(CatalogResult::TimedOut, i18n("The signed catalog client timed out."));
    });
    process->start(client, {QStringLiteral("catalog")});
}

void EmberBSDBackend::applyCatalog(const QByteArray &output, const QString &failure, const QByteArray &details)
{
    if (!failure.isEmpty()) {
        const QString detail = QString::fromUtf8(details).trimmed();
        m_error = detail.isEmpty() ? failure : failure + QLatin1Char('\n') + i18n("Details: %1", detail.left(680));
        Q_EMIT passiveMessage(m_error);
    } else {
        const QJsonObject root = QJsonDocument::fromJson(output).object();
        if (root.value(QStringLiteral("schema")).toString() != QLatin1String("emberbsd.catalog-index.v1")) {
            m_error = i18n("The signed catalog client returned an unexpected index.");
            Q_EMIT passiveMessage(m_error);
        } else {
            QHash<QStringList, EmberBSDResource *> previous;
            for (EmberBSDResource *resource : m_resources)
                previous.insert(resource->catalogKey(), resource);
            QSet<QStringList> seen;
            QVector<EmberBSDResource *> resources;
            auto addResource = [&](EmberBSDResource *candidate) {
                const QStringList key = candidate->catalogKey();
                if (seen.contains(key)) {
                    delete candidate;
                    return;
                }
                seen.insert(key);
                if (auto *existing = previous.take(key)) {
                    existing->updateFrom(*candidate);
                    delete candidate;
                    resources.append(existing);
                } else {
                    resources.append(candidate);
                }
            };
            const QString releaseId = root.value(QStringLiteral("release_id")).toString();
            for (const QJsonValue &value : root.value(QStringLiteral("packages")).toArray()) {
                const QJsonObject package = value.toObject();
                const auto base = package.value(QStringLiteral("base")).toString();
                const auto version = package.value(QStringLiteral("version")).toString();
                if (base.isEmpty() || version.isEmpty() || package.value(QStringLiteral("pkgname")).toString() != base + QLatin1Char('-') + version)
                    continue;
                bool desktop = false;
                if (package.value(QStringLiteral("role")).toString() == QLatin1String("desktop")) {
                    for (const QJsonValue &desktopValue : package.value(QStringLiteral("desktops")).toArray()) {
                        auto *resource = new EmberBSDResource(package, desktopValue.toObject(), releaseId, this);
                        if (resource->isDesktop()) {
                            addResource(resource);
                            desktop = true;
                        } else {
                            delete resource;
                        }
                    }
                }
                if (!desktop)
                    addResource(new EmberBSDResource(package, {}, releaseId, this));
            }
            m_resources = std::move(resources);
            for (EmberBSDResource *resource : std::as_const(previous)) {
                resource->invalidate();
                Q_EMIT resourceRemoved(resource);
                resource->deleteLater();
            }
            m_error.clear();
            m_binding = root.value(QStringLiteral("desktop_binding")).toString();
            m_desktopCount = 0;
            for (EmberBSDResource *resource : m_resources) {
                if (resource->isDesktop())
                    ++m_desktopCount;
            }
            const QJsonObject counts = root.value(QStringLiteral("counts")).toObject();
            qInfo().noquote() << QStringLiteral("emberbsd-desktop") << releaseId
                              << QStringLiteral("desktop") << m_desktopCount
                              << QStringLiteral("packages") << counts.value(QStringLiteral("total")).toInt()
                              << QStringLiteral("binding") << m_binding;
        }
    }
    m_ready = true;
    completePending();
    if (m_error.isEmpty())
        Q_EMIT allDataChanged({});
    Q_EMIT contentsChanged();
    Q_EMIT fetchingUpdatesProgressChanged();
}

void EmberBSDBackend::completePending()
{
    if (!m_ready)
        return;
    const auto pending = std::exchange(m_pending, {});
    for (const PendingSearch &item : pending) {
        if (!item.stream)
            continue;
        item.stream->deliver(match(item.filter));
    }
}

QVector<StreamResult> EmberBSDBackend::match(const Filters &filter) const
{
    QVector<StreamResult> found;
    const bool allPackages = filter.category && filter.category->matchesCategoryName(QStringLiteral("packages"));
    const bool components = filter.category && filter.category->matchesCategoryName(QStringLiteral("components"));
    for (EmberBSDResource *resource : m_resources) {
        if (!filter.resourceUrl.isEmpty() && resource->url() != filter.resourceUrl)
            continue;
        if (components) {
            if (!resource->isComponent())
                continue;
        } else if (!allPackages && !resource->isDesktop()) {
            continue;
        }
        if (!filter.search.isEmpty() && !resource->matchesText(filter.search))
            continue;
        if (filter.shouldFilter(resource))
            found.append(StreamResult(resource));
    }
    return found;
}

ResultsStream *EmberBSDBackend::search(const Filters &filter)
{
    if (filter.state == AbstractResource::Upgradeable) {
        const QVector<StreamResult> result = m_updateState.canApply()
            ? QVector<StreamResult>{StreamResult(m_systemResource)} : QVector<StreamResult>{};
        return new ResultsStream(QStringLiteral("emberbsd-system-update"), result);
    }
    return searchCatalog(filter);
}

ResultsStream *EmberBSDBackend::searchCatalog(const Filters &filter)
{
    auto *stream = new EmberBSDResultsStream;
    m_pending.append(PendingSearch{stream, filter});
    QTimer::singleShot(0, this, [this] {
        if (!m_ready && !m_process)
            reload();
        else
            completePending();
    });
    return stream;
}

AbstractReviewsBackend *EmberBSDBackend::reviewsBackend() const
{
    return nullptr;
}

AbstractBackendUpdater *EmberBSDBackend::backendUpdater() const
{
    return m_updater;
}

int EmberBSDBackend::updatesCount() const
{
    return m_updateState.canApply() ? 1 : 0;
}

int EmberBSDBackend::fetchingUpdatesProgress() const
{
    return m_checkProcess ? 0 : 100;
}

QString EmberBSDBackend::displayName() const
{
    return QStringLiteral("EmberBSD");
}

bool EmberBSDBackend::hasApplications() const
{
    return true;
}

InlineMessage *EmberBSDBackend::explainDysfunction() const
{
    if (!m_error.isEmpty())
        return new InlineMessage(InlineMessage::Error, QStringLiteral("dialog-error"), m_error);
    if (m_catalogReloadPending && catalogUpdateBusy())
        return new InlineMessage(InlineMessage::Information, QStringLiteral("package-x-generic"), i18n("An update is in progress. The package catalog will refresh when it finishes."));
    if (!m_ready && !m_process && !m_catalogReloadTimer.isActive())
        return nullptr;
    if (!m_ready)
        return new InlineMessage(InlineMessage::Information, QStringLiteral("package-x-generic"), i18n("Reading the signed package catalog."));
    if (m_desktopCount == 0) {
        const QString message = m_binding == QLatin1String("unavailable")
            ? i18n("Installed desktop files could not be read. Application cards are omitted. Packages stay in All packages.")
            : i18n("No installed desktop application matched the signed catalog. Packages stay in All packages.");
        return new InlineMessage(InlineMessage::Information, QStringLiteral("package-x-generic"), message);
    }
    return nullptr;
}

Transaction *EmberBSDBackend::refused(AbstractResource *app, Transaction::Role role)
{
    return new RefusedTransaction(app, role);
}

void EmberBSDBackend::installFinished()
{
    m_installing = false;
    scheduleCatalogReload();
}

void EmberBSDBackend::reportInstall(const QString &text)
{
    const QString detail = text.trimmed();
    if (!detail.isEmpty())
        Q_EMIT passiveMessage(detail.left(800));
}

namespace {
const QRegularExpression packageRootPattern(QStringLiteral("^[A-Za-z0-9][A-Za-z0-9._+-]*(?:/[A-Za-z0-9][A-Za-z0-9._+-]*)+$"));

bool catalogRoot(const QString &root)
{
    return packageRootPattern.match(root).hasMatch() && !root.split(QLatin1Char('/')).contains(QStringLiteral(".."));
}
}

/*
 * pkexec runs the helper as root. This user process cannot stop it. Thus the
 * transaction is not cancellable. The authorization dialog has its own
 * cancel, which ends the helper with a refusal.
 *
 * The backend owns the transaction. Catalog resources are replaced on each
 * reload, so a resource is not a safe owner. A terminal status lets Discover
 * delete the transaction later. finish() releases the backend on every
 * terminal path, including destruction before the process callback.
 */
class InstallTransaction : public Transaction
{
public:
    InstallTransaction(EmberBSDBackend *backend, EmberBSDResource *app)
        : Transaction(app, InstallRole, {}, true)
        , m_backend(backend)
        , m_system(app == backend->m_systemResource)
        , m_root(app->packageRoot())
        , m_base(app->packageName())
        , m_version(app->availableVersion())
    {
        setParent(backend);
        setCancellable(false);
        setStatus(QueuedStatus);
        QTimer::singleShot(0, this, [this] {
            start();
        });
    }

    ~InstallTransaction() override
    {
        release(m_process);
        finish();
    }

    void cancel() override
    {
    }

    QString name() const override
    {
        return m_system ? i18n("EmberBSD system update") : i18n("Install");
    }

private:
    void start()
    {
        if (!m_backend) {
            fail(QString());
            return;
        }
        QProcess *process = m_process = new QProcess(this);
        process->setProgram(QStringLiteral("/usr/pkg/bin/pkexec"));
        if (m_system)
            process->setArguments({client, QStringLiteral("apply")});
        else
            process->setArguments({client, QStringLiteral("install"), m_root, QStringLiteral("--pkgname"), m_base + QLatin1Char('-') + m_version});
        connect(process, &QProcess::readyReadStandardError, this, [this, process] {
            m_detail += QString::fromUtf8(process->readAllStandardError());
            m_detail = m_detail.right(4096);
        });
        connect(process, &QProcess::finished, this, [this, process](int code, QProcess::ExitStatus status) {
            m_process = nullptr;
            if (status != QProcess::NormalExit || code != 0) {
                // pkexec reserves 126 and 127 for a cancelled or denied authorization.
                if (status == QProcess::NormalExit && code == 126)
                    fail(i18n("Authorization was canceled."), m_detail);
                else if (status == QProcess::NormalExit && code == 127)
                    fail(i18n("Authorization was denied."), m_detail);
                else
                    fail(m_system ? i18n("The system update could not be applied.") : i18n("The package could not be installed."), m_detail);
                return;
            }
            if (m_system) {
                succeed();
                return;
            }
            const auto result = process->readAllStandardOutput().trimmed();
            if (result == "idle") {
                confirmInstalled();
            } else if (result == "ready") {
                const auto name = m_base + QLatin1Char('-') + m_version;
                m_backend->m_updateState.refresh();
                if (!m_backend->emberStagedPackages().contains(name)) {
                    fail(i18n("The prepared update does not list %1.", name));
                    return;
                }
                m_staged = true;
                m_backend->reportInstall(i18n("%1 will be installed after restart.", name));
                succeed();
            } else {
                fail(i18n("The package installer returned an unknown result."));
            }
        });
        connect(process, &QProcess::errorOccurred, this, [this, process](QProcess::ProcessError error) {
            if (error == QProcess::FailedToStart) {
                m_process = nullptr;
                process->deleteLater();
                fail(i18n("The authorization helper could not start."), process->errorString());
            }
        });
        setStatus(CommittingStatus);
        process->start();
    }

    void confirmInstalled()
    {
        QProcess *check = m_process = new QProcess(this);
        connect(check, &QProcess::finished, this, [this, check](int code, QProcess::ExitStatus) {
            m_process = nullptr;
            const QString installed = QString::fromUtf8(check->readAllStandardOutput()).trimmed();
            check->deleteLater();
            const QString expected = m_base + QLatin1Char('-') + m_version;
            if (code != 0 || installed != expected) {
                fail(i18n("The package database does not list %1.", expected));
                return;
            }
            succeed();
        });
        connect(check, &QProcess::errorOccurred, this, [this, check](QProcess::ProcessError) {
            if (check->state() == QProcess::NotRunning) {
                m_process = nullptr;
                check->deleteLater();
                fail(i18n("The package database could not be checked."), check->errorString());
            }
        });
        check->start(QStringLiteral("/usr/sbin/pkg_info"), {QStringLiteral("-e"), m_base});
    }

    void succeed()
    {
        const QPointer<EmberBSDBackend> backend = m_backend;
        const bool reloadCatalog = !m_system && !m_staged;
        finish();
        if (backend)
            backend->m_updateState.refresh();
        setProgress(100);
        setStatus(DoneStatus);
        if (backend && reloadCatalog)
            backend->requestCatalogReload();
    }

    // Every error path ends here: release the backend, then the terminal status.
    void fail(const QString &text, const QString &details = {})
    {
        const QString detail = details.trimmed();
        if (m_backend)
            m_backend->reportInstall(detail.isEmpty() ? text : text + QLatin1Char('\n') + i18n("Details: %1", detail.left(680)));
        finish();
        setStatus(DoneWithErrorStatus);
    }

    // A running process must outlive this transaction. pkexec runs as root
    // and ignores a signal from this user, so ~QProcess would block.
    void release(QProcess *process)
    {
        if (!process)
            return;
        disconnect(process, nullptr, this, nullptr);
        if (process->state() != QProcess::NotRunning) {
            process->setParent(nullptr);
            connect(process, &QProcess::finished, process, &QObject::deleteLater);
        }
    }

    void finish()
    {
        if (m_finished)
            return;
        m_finished = true;
        if (m_backend)
            m_backend->installFinished();
        m_backend = nullptr;
    }

    QPointer<EmberBSDBackend> m_backend;
    QProcess *m_process = nullptr;
    const bool m_system;
    QString m_root;
    QString m_base;
    QString m_version;
    QString m_detail;
    bool m_staged = false;
    bool m_finished = false;
};

Transaction *EmberBSDBackend::installApplication(AbstractResource *app, const AddonList &)
{
    auto *resource = qobject_cast<EmberBSDResource *>(app);
    if (m_checkProcess)
        return refused(app, Transaction::InstallRole);
    // A running reload (m_process) replaces every resource. Install and reload never overlap.
    if (app == m_systemResource) {
        m_updateState.refresh();
        if (m_installing || !m_updateState.canApply())
            return refused(app, Transaction::InstallRole);
        m_installing = true;
        return new InstallTransaction(this, m_systemResource);
    }
    m_updateState.refresh();
    if (!m_resources.contains(resource) || m_installing || m_process || m_updateState.needsReboot() || resource->catalogAction() != QLatin1String("available") || !catalogRoot(resource->packageRoot()))
        return refused(app, Transaction::InstallRole);
    m_installing = true;
    return new InstallTransaction(this, resource);
}

Transaction *EmberBSDBackend::removeApplication(AbstractResource *app)
{
    return refused(app, Transaction::RemoveRole);
}

void EmberBSDBackend::checkForUpdates()
{
    if (m_checkProcess || m_installing)
        return;
    // pkexec can outlive the window. Reap it when it exits without blocking the GUI.
    auto *process = new QProcess;
    connect(process, &QProcess::finished, process, &QObject::deleteLater);
    connect(process, &QProcess::errorOccurred, process, [process](QProcess::ProcessError error) {
        if (error == QProcess::FailedToStart)
            process->deleteLater();
    });
    auto *deadline = new QTimer(process);
    deadline->setSingleShot(true);
    m_checkProcess = process;
    Q_EMIT fetchingUpdatesProgressChanged();

    const QJsonObject initialCatalogState = m_catalogState;
    auto finish = [this, process, deadline](const QString &failure) {
        if (m_checkProcess != process)
            return;
        deadline->stop();
        m_checkProcess = nullptr;
        Q_EMIT fetchingUpdatesProgressChanged();
        if (!failure.isEmpty())
            Q_EMIT passiveMessage(failure);
    };
    connect(process, &QProcess::errorOccurred, this, [process, finish](QProcess::ProcessError error) {
        if (error == QProcess::FailedToStart)
            finish(i18n("Could not check for updates.") + QLatin1Char('\n') + process->errorString());
    });
    connect(process, &QProcess::finished, this, [this, process, finish, initialCatalogState](int code, QProcess::ExitStatus status) {
        // A timed-out check can still publish a confirmed state.
        m_updateState.refresh();
        if (status == QProcess::NormalExit && code == 0) {
            if (m_catalogState == initialCatalogState)
                requestCatalogReload();
            finish({});
            return;
        }
        QString error = i18n("Could not check for updates.");
        if (status == QProcess::NormalExit && code == 126)
            error = i18n("Authorization was canceled.");
        else if (status == QProcess::NormalExit && code == 127)
            error = i18n("Authorization was denied.");
        const QString detail = QString::fromUtf8(process->readAllStandardError()).trimmed();
        if (!detail.isEmpty())
            error += QLatin1Char('\n') + i18n("Details: %1", detail.left(680));
        finish(error);
    });
    connect(deadline, &QTimer::timeout, this, [finish] {
        finish(i18n("The signed catalog client timed out."));
    });
    deadline->start(catalogTimeoutMs);
    process->start(QStringLiteral("/usr/pkg/bin/pkexec"), {QStringLiteral("--disable-internal-agent"), client, QStringLiteral("check")});
}

#include "EmberBSDBackend.moc"
#include "moc_EmberBSDBackend.cpp"
