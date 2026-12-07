/*
 * SPDX-License-Identifier: GPL-2.0-only OR GPL-3.0-only OR LicenseRef-KDE-Accepted-GPL
 * SPDX-FileCopyrightText: 2026 EmberBSD contributors
 */

#pragma once

#include "EmberUpdateState.h"

#include <Transaction/Transaction.h>
#include <resources/AbstractResourcesBackend.h>

#include <QFileSystemWatcher>
#include <QPointer>
#include <QTimer>
#include <QVector>

class EmberBSDResource;
class InstallTransaction;
class QProcess;
class StandardBackendUpdater;

class EmberBSDResultsStream : public ResultsStream
{
public:
    EmberBSDResultsStream()
        : ResultsStream(QStringLiteral("emberbsd"))
    {
    }

    void deliver(const QVector<StreamResult> &resources)
    {
        if (!resources.isEmpty())
            Q_EMIT resourcesFound(resources);
        finish();
    }
};

class EmberBSDBackend : public AbstractResourcesBackend
{
    Q_OBJECT
    Q_PROPERTY(QString emberUpdateStatus READ emberUpdateStatus NOTIFY emberUpdateStatusChanged)
    Q_PROPERTY(bool emberRestartRequired READ emberRestartRequired NOTIFY emberUpdateStatusChanged)
    Q_PROPERTY(QStringList emberStagedPackages READ emberStagedPackages NOTIFY emberUpdateStatusChanged)
    friend class InstallTransaction;
public:
    explicit EmberBSDBackend(QObject *parent = nullptr);

    QString emberUpdateStatus() const;
    QStringList emberStagedPackages() const;
    bool emberRestartRequired() const { return m_updateState.needsReboot(); }
    bool isValid() const override;
    ResultsStream *search(const Filters &search) override;
    AbstractReviewsBackend *reviewsBackend() const override;
    AbstractBackendUpdater *backendUpdater() const override;
    int updatesCount() const override;
    int fetchingUpdatesProgress() const override;
    QString displayName() const override;
    bool hasApplications() const override;
    InlineMessage *explainDysfunction() const override;
    Transaction *installApplication(AbstractResource *app, const AddonList &addons) override;
    Transaction *removeApplication(AbstractResource *app) override;
    void checkForUpdates() override;

Q_SIGNALS:
    void emberUpdateStatusChanged();

private:
    ResultsStream *searchCatalog(const Filters &filter);
    struct PendingSearch {
        QPointer<EmberBSDResultsStream> stream;
        Filters filter;
    };

    void refreshCatalogState();
    void requestCatalogReload();
    void scheduleCatalogReload();
    bool catalogUpdateBusy() const;
    void reload();
    void applyCatalog(const QByteArray &output, const QString &failure, const QByteArray &details = {});
    void completePending();
    QVector<StreamResult> match(const Filters &filter) const;
    Transaction *refused(AbstractResource *app, Transaction::Role role);
    void installFinished();
    void reportInstall(const QString &text);

    QVector<EmberBSDResource *> m_resources;
    QVector<PendingSearch> m_pending;
    EmberUpdateState m_updateState;
    QJsonObject m_catalogState;
    QFileSystemWatcher m_packageInventory;
    QTimer m_catalogReloadTimer;
    EmberBSDResource *m_systemResource;
    StandardBackendUpdater *m_updater = nullptr;
    QProcess *m_process = nullptr;
    QProcess *m_checkProcess = nullptr;
    QString m_error;
    QString m_binding;
    int m_desktopCount = 0;
    bool m_catalogReloadPending = false;
    bool m_catalogRetried = false;
    bool m_ready = false;
    bool m_installing = false;
};
