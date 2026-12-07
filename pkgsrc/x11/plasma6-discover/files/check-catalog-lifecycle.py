#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.

"""Exercise the production Discover catalog methods with real Qt Core processes.

The fixture substitutes the executable paths, exposes the backend state and
provides minimal Discover resource and stream types. It installs no packages
and uses neither a live SDK configuration nor D-Bus.
"""

import argparse
from pathlib import Path
import re
import subprocess
import sys
import tempfile

SOURCE = Path(__file__).with_name("EmberBSDBackend") / "EmberBSDBackend.cpp"

CMAKE = """
cmake_minimum_required(VERSION 3.20)
project(CatalogLifecycle LANGUAGES CXX)
find_package(Qt6 REQUIRED COMPONENTS Core)
add_executable(check-catalog main.cpp)
target_compile_features(check-catalog PRIVATE cxx_std_20)
target_compile_definitions(check-catalog PRIVATE QT_USE_QSTRINGBUILDER)
target_link_libraries(check-catalog PRIVATE Qt6::Core)
set_target_properties(check-catalog PROPERTIES BUILD_RPATH "$<TARGET_FILE_DIR:Qt6::Core>")
"""

CLIENT = """#!/bin/sh
if [ "$#" -eq 3 ] && [ "$3" = check ]; then
    /bin/sleep 0.25
    exit 0
fi
[ "$#" -eq 1 ] && [ "$1" = catalog ] || exit 64
case "$EMBER_DISCOVER_TEST_CASE" in
hang) exec /bin/sleep 10 ;;
error) echo 'Catalog fixture error' >&2; exit 7 ;;
raced-error) /bin/sleep 0.15; echo 'Catalog fixture error' >&2; exit 7 ;;
slow-ok) /bin/sleep 0.05 ;;
esac
echo '{"schema":"emberbsd.catalog-index.v1","release_id":"fixture","desktop_binding":"unavailable","counts":{"total":1},"packages":[{"base":"curl","version":"8.23.0","pkgname":"curl-8.23.0"}]}'
"""

STUBS = r"""
#include <QCoreApplication>
#include <QElapsedTimer>
#include <QHash>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QPointer>
#include <QProcess>
#include <QSet>
#include <QString>
#include <QThread>
#include <QTimer>
#include <QVector>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <utility>

static QString client;
static QString config;
// Use a short timeout while keeping the production QTimer call unchanged.
int catalogTimeoutMs = 2000;
constexpr int catalogSettleMs = 20;

QString i18n(const char *message) { return QString::fromUtf8(message); }
QString i18n(const char *message, const QString &argument) { return QString::fromUtf8(message).arg(argument); }

struct Filters {};
using StreamResult = int;
class ResultsStream : public QObject {
public:
    int deliveries = 0;
    qsizetype results = 0;

    void deliver(const QVector<StreamResult> &items)
    {
        ++deliveries;
        results = items.size();
    }
};
using EmberBSDResultsStream = ResultsStream;

class EmberBSDResource : public QObject {
public:
    enum State { None, Installed, Broken };
    EmberBSDResource(const QJsonObject &package, const QJsonObject &desktop, const QString &release, QObject *parent)
        : QObject(parent)
        , m_desktopId(desktop.value("id").toString())
        , m_packageId(package.value("base").toString())
        , m_root(package.value("root").toString())
    {
        m_catalog.version = package.value("version").toString();
        m_catalog.action = package.value("action").toString();
        m_catalog.installedPackage = package.value("installed_pkgname").toString();
        m_catalog.releaseId = release;
        m_catalog.name = desktop.value("name").toString();
        m_catalog.icon = desktop.value("icon").toString();
        if (!m_desktopId.isEmpty()) {
            m_catalog.exec = {"fixture"};
            m_catalog.state = Installed;
        }
    }
    bool isDesktop() const { return !m_desktopId.isEmpty(); }
    QStringList catalogKey() const;
    void updateFrom(EmberBSDResource &replacement);
    void invalidate();
    void stateChanged() { ++states; ++versions; ++sizes; }
    void versionsChanged() { ++versions; }
    void sizeChanged() { ++sizes; }
    void iconChanged() { ++icons; }
    void longDescriptionChanged() { ++descriptions; }
    void metadataChanged() { ++metadata; }

    // METADATA_DECLARATION
    QString m_desktopId;
    QString m_packageId;
    QString m_root;
    Metadata m_catalog;
    int states = 0;
    int versions = 0;
    int sizes = 0;
    int icons = 0;
    int descriptions = 0;
    int metadata = 0;
};

class UpdateState {
public:
    QJsonObject value() const { return state; }
    void refresh()
    {
        if (refreshed)
            refreshed();
    }

    QJsonObject state;
    std::function<void()> refreshed;
};

class EmberBSDBackend : public QObject {
public:
    struct PendingSearch {
        QPointer<EmberBSDResultsStream> stream;
        Filters filter;
    };
    EmberBSDBackend()
    {
        m_catalogReloadTimer.setSingleShot(true);
        connect(&m_catalogReloadTimer, &QTimer::timeout, this, &EmberBSDBackend::reload);
    }

    void checkForUpdates();
    void refreshCatalogState();
    void requestCatalogReload();
    void scheduleCatalogReload();
    bool catalogUpdateBusy() const;
    void installFinished();
    void reload();
    // APPLY_CATALOG_DECLARATION
    void completePending();
    ResultsStream *searchCatalog(const Filters &);
    QVector<StreamResult> match(const Filters &) const { return QVector<StreamResult>(m_resources.size()); }
    void passiveMessage(const QString &) { ++errors; }
    void fetchingUpdatesProgressChanged() {}
    void contentsChanged()
    {
        ++completions;
        if (completed)
            completed();
    }
    void resourceRemoved(EmberBSDResource *resource)
    {
        if (removed)
            removed(resource);
    }
    void allDataChanged(const QVector<QByteArray> &) {}

    QVector<EmberBSDResource *> m_resources;
    QVector<PendingSearch> m_pending;
    UpdateState m_updateState;
    QJsonObject m_catalogState;
    QTimer m_catalogReloadTimer;
    QProcess *m_process = nullptr;
    QProcess *m_checkProcess = nullptr;
    QString m_error;
    QString m_binding;
    bool m_catalogReloadPending = false;
    bool m_catalogRetried = false;
    bool m_installing = false;
    bool m_ready = false;
    int m_desktopCount = 0;
    int completions = 0;
    int catalogReads = 0;
    int errors = 0;
    std::function<void()> completed;
    std::function<void(EmberBSDResource *)> removed;
};
"""

MAIN = r"""
static void require(bool condition, const char *message)
{
    if (!condition) {
        std::fprintf(stderr, "%s\n", message);
        std::exit(1);
    }
}

static void pumpUntil(const std::function<bool()> &done)
{
    QElapsedTimer timer;
    timer.start();
    while (!done() && timer.elapsed() < 4000) {
        QCoreApplication::processEvents();
        QCoreApplication::sendPostedEvents(nullptr, QEvent::DeferredDelete);
        QThread::msleep(1);
    }
}

static void checkRequest(EmberBSDBackend &backend, int generation, bool success)
{
    const int errors = backend.errors;
    catalogTimeoutMs = config == QStringLiteral("hang") ? 150 : 2000;
    backend.reload();
    const QPointer<QProcess> first = backend.m_process;
    backend.reload();
    require(first == backend.m_process, "second reload replaced the in-flight process");
    auto one = QPointer<ResultsStream>(backend.searchCatalog(Filters{}));
    auto two = QPointer<ResultsStream>(backend.searchCatalog(Filters{}));
    delete backend.searchCatalog(Filters{}); // Closing a search must not strand pending work.
    pumpUntil([&] { return !first && backend.completions == generation; });
    require(backend.m_ready, "backend did not become ready");
    require(!backend.m_process, "in-flight process was not released");
    require(!first, "retired child was not deleted");
    require(backend.m_pending.empty(), "pending searches were not released");
    require(backend.completions == generation, "catalog completed more or less than once");
    require(one->deliveries == 1 && two->deliveries == 1, "pending search completion was not unique");
    require(one->results == (success ? 1 : 0) && two->results == one->results,
            "pending search got unexpected results");
    require(backend.m_error.isEmpty() == success, "unexpected catalog error state");
    require(backend.errors == errors + (success ? 0 : 1), "unexpected error emission count");
    if (config == QStringLiteral("error"))
        require(backend.m_error == QStringLiteral("The signed catalog client failed.\nDetails: Catalog fixture error"),
                "catalog error did not preserve its summary and diagnostic");
    delete one;
    delete two;
}

static void reloadDuringTimeoutCompletion()
{
    EmberBSDBackend backend;
    config = QStringLiteral("hang");
    catalogTimeoutMs = 150;
    qputenv("EMBER_DISCOVER_TEST_CASE", config.toUtf8());
    backend.reload();
    const QPointer<QProcess> retired = backend.m_process;
    const QPointer<ResultsStream> expired = backend.searchCatalog(Filters{});
    QPointer<ResultsStream> next;
    QPointer<QProcess> replacement;
    bool lateFinishedDuringReload = false;
    QObject::connect(retired, &QProcess::finished, &backend, [&] {
        lateFinishedDuringReload = replacement && backend.m_process == replacement;
    });
    backend.completed = [&] {
        if (backend.completions != 1)
            return;
        require(backend.m_error.contains(QStringLiteral("timed out")),
                "timeout did not report its diagnostic");
        require(expired->deliveries == 1 && expired->results == 0,
                "timed-out pending search did not finish once");
        config = QStringLiteral("slow-ok");
        catalogTimeoutMs = 2000;
        qputenv("EMBER_DISCOVER_TEST_CASE", config.toUtf8());
        backend.reload();
        replacement = backend.m_process;
        require(replacement && replacement != retired, "timeout completion could not start reload");
        next = backend.searchCatalog(Filters{});
    };
    pumpUntil([&] { return backend.completions == 2 && !retired && !replacement; });
    require(lateFinishedDuringReload, "old finished signal did not reach the active reload");
    require(!retired && !replacement, "one of the two processes was not reaped");
    require(backend.completions == 2 && backend.errors == 1 && backend.m_ready,
            "late finished signal disturbed the current catalog read");
    require(expired->deliveries == 1 && next && next->deliveries == 1 && next->results == 1,
            "late finished signal lost or duplicated a pending result");
    delete expired;
    delete next;
}


static void setState(EmberBSDBackend &backend, const char *status, int checkedAt, const char *release, const char *package)
{
    backend.m_updateState.state = QJsonObject{
        {"status", status}, {"checked_at", checkedAt}, {"release_id", release},
        {"available", QJsonObject{{"packages", QJsonArray{package}}}},
    };
    backend.refreshCatalogState();
}

static void refreshFromState()
{
    EmberBSDBackend backend;
    setState(backend, "idle", 1, "old", "curl-8.22");
    require(!backend.m_process && !backend.m_catalogReloadPending, "startup eagerly loaded the store");
    config = QStringLiteral("slow-ok");
    qputenv("EMBER_DISCOVER_TEST_CASE", config.toUtf8());
    backend.reload();
    setState(backend, "checking", 2, "new", "curl-8.23");
    setState(backend, "preparing", 2, "new", "curl-8.23");
    require(!backend.m_catalogReloadPending, "progress queued a catalog read");
    setState(backend, "available", 2, "new", "curl-8.23");
    setState(backend, "available", 3, "newer", "curl-8.24");
    require(backend.m_catalogReloadPending, "confirmed state during a read was lost");
    pumpUntil([&] { return backend.completions == 1; });
    require(backend.catalogReads == 2 && backend.completions == 1 && !backend.m_catalogReloadPending,
            "state did not coalesce into one extra read");
    setState(backend, "ready", 3, "newer", "curl-8.24");
    QCoreApplication::processEvents();
    require(!backend.m_process && !backend.m_catalogReloadPending, "status-only transition queued a read");

    backend.m_installing = true;
    backend.requestCatalogReload(); // The installed package database changed.
    QCoreApplication::processEvents();
    require(!backend.m_process && backend.m_catalogReloadPending, "inventory change replaced resources during installation");
    backend.installFinished();
    backend.requestCatalogReload(); // Transaction completion arrives before the queued read.
    pumpUntil([&] { return backend.completions == 2; });
    require(backend.catalogReads == 3 && backend.completions == 2 && !backend.m_catalogReloadPending,
            "installation changes did not coalesce");
}

static void refreshAfterLateCheck()
{
    EmberBSDBackend backend;
    config = QStringLiteral("ok");
    qputenv("EMBER_DISCOVER_TEST_CASE", config.toUtf8());
    setState(backend, "idle", 1, "old", "curl-8.22");
    checkRequest(backend, 1, true);
    backend.m_updateState.refreshed = [&] { setState(backend, "available", 2, "new", "curl-8.23"); };
    catalogTimeoutMs = 100;
    backend.checkForUpdates();
    const QPointer<QProcess> check = backend.m_checkProcess;
    pumpUntil([&] { return !backend.m_checkProcess; });
    require(check && backend.errors == 1 && backend.completions == 1, "GUI timeout did not release only the manual check");
    pumpUntil([&] { return !check && backend.completions == 2; });
    require(!check && backend.completions == 2 && backend.errors == 1, "late check did not reload once");
}

static void retryInventoryRace(bool idleBeforeFailure)
{
    EmberBSDBackend backend;
    config = QStringLiteral("ok");
    qputenv("EMBER_DISCOVER_TEST_CASE", config.toUtf8());
    setState(backend, "idle", 1, "old", "curl-8.22");
    checkRequest(backend, 1, true);
    const QPointer<EmberBSDResource> detail = backend.m_resources.first();

    qputenv("EMBER_DISCOVER_TEST_CASE", "raced-error");
    backend.reload();
    const auto search = QPointer<ResultsStream>(backend.searchCatalog(Filters{}));
    const QPointer<QProcess> reader = backend.m_process;
    setState(backend, "preparing", 2, "new", "curl-8.23");
    backend.requestCatalogReload(); // A package inventory notification arrives during replacement.
    qputenv("EMBER_DISCOVER_TEST_CASE", "ok");
    if (idleBeforeFailure)
        setState(backend, "idle", 2, "new", "");
    pumpUntil([&] { return !reader; });
    require(detail && backend.m_resources.first() == detail && backend.errors == 0 && search->deliveries == 0,
            "transient reader failure discarded a detail, failed a search or reached the user");
    if (!idleBeforeFailure) {
        require(!backend.m_process && backend.catalogReads == 2, "reader restarted before package confirmation");
        setState(backend, "idle", 2, "new", "");
    }
    pumpUntil([&] { return backend.completions == 2; });
    require(backend.errors == 0 && backend.catalogReads == 3 && search->deliveries == 1 && search->results == 1,
            "confirmed inventory did not trigger exactly one clean retry");
    delete search;

    qputenv("EMBER_DISCOVER_TEST_CASE", "error");
    backend.reload();
    const auto failed = QPointer<ResultsStream>(backend.searchCatalog(Filters{}));
    pumpUntil([&] { return backend.completions == 3; });
    require(backend.errors == 1 && backend.catalogReads == 5 && detail && backend.m_resources.first() == detail
                && failed->deliveries == 1 && failed->results == 1 && backend.m_error.contains("Catalog fixture error"),
            "permanent inventory failure did not report once and retain the last good catalog");
    delete failed;
}

static void deferInitialCatalogRead()
{
    EmberBSDBackend backend;
    setState(backend, "preparing", 1, "fixture", "curl-8.23");
    catalogTimeoutMs = 100;
    const auto search = QPointer<ResultsStream>(backend.searchCatalog(Filters{}));
    pumpUntil([&] { return backend.completions == 1; });
    require(backend.catalogReads == 0 && backend.errors == 0 && search->deliveries == 1 && search->results == 0,
            "initial loading during a transaction showed an error or did not terminate");
    backend.m_updateState.state.insert("status", "idle");
    backend.refreshCatalogState();
    pumpUntil([&] { return backend.catalogReads == 1 && !backend.m_process; });
    require(backend.catalogReads == 1 && backend.errors == 0 && backend.m_resources.size() == 1,
            "initial catalog did not resume after the update ended");
    delete search;
}

static void retainOpenDetail()
{
    EmberBSDBackend backend;
    auto apply = [&](const QString &version, const QString &action, const QString &name, bool desktop) {
        const QString pkgname = "ember-browser-" + version;
        QJsonObject package{
            {"root", "www/ember-browser"}, {"base", "ember-browser"},
            {"version", version}, {"pkgname", pkgname}, {"action", action},
        };
        if (desktop) {
            package.insert("role", "desktop");
            package.insert("desktops", QJsonArray{
                QJsonObject{{"id", "browser"}, {"name", name}, {"icon", name}},
                QJsonObject{{"id", "private-browser"}, {"name", "Private browser"}},
            });
        }
        backend.applyCatalog(QJsonDocument(QJsonObject{
            {"schema", "emberbsd.catalog-index.v1"}, {"release_id", "fixture"},
            {"packages", QJsonArray{package}},
        }).toJson(), {}, {});
    };
    apply("1.0", "installed", "Browser", true);
    require(backend.m_resources.size() == 2, "desktop identities were collapsed");
    QPointer<EmberBSDResource> detail = backend.m_resources.first();
    QPointer<EmberBSDResource> second = backend.m_resources.last();
    apply("1.0", "installed", "Browser", true);
    require(detail == backend.m_resources.first() && detail->versions == 0 && detail->metadata == 0,
            "unchanged detail was replaced or notified");
    apply("2.0", "upgrade", "New Browser", true);
    require(detail == backend.m_resources.first() && second == backend.m_resources.last(), "open details lost QObject identity");
    require(detail->m_catalog.version == "2.0" && detail->m_catalog.action == "upgrade"
                && detail->m_catalog.name == "New Browser" && detail->versions == 1 && detail->states == 1
                && detail->metadata == 1 && detail->icons == 1 && detail->descriptions == 1,
            "retained detail did not get fresh fields and notifications");

    int removed = 0;
    backend.removed = [&](EmberBSDResource *resource) {
        ++removed;
        require(resource == detail || resource == second, "unexpected resource announced removed");
        require(resource->m_catalog.action.isEmpty() && resource->m_catalog.exec.isEmpty()
                    && resource->m_catalog.state == EmberBSDResource::Broken,
                "removed resource remained actionable during removal signal");
    };
    apply("2.0", "available", {}, false);
    require(removed == 2 && backend.m_resources.size() == 1 && backend.m_resources.first() != detail,
            "removed desktop leaked into the package search");
    pumpUntil([&] { return !detail && !second; });
    require(!detail && !second, "retired detail resources were not released");
}

int main(int argc, char **argv)
{
    QCoreApplication app(argc, argv);
    require(argc == 3, "expected fixture client and case");
    client = QString::fromLocal8Bit(argv[1]);
    config = QString::fromLocal8Bit(argv[2]);
    qputenv("EMBER_DISCOVER_TEST_CASE", config.toUtf8());
    if (config == QStringLiteral("late-finished")) {
        reloadDuringTimeoutCompletion();
        return 0;
    }
    if (config == QStringLiteral("shared-state")) {
        refreshFromState();
        return 0;
    }
    if (config == QStringLiteral("late-check")) {
        refreshAfterLateCheck();
        return 0;
    }
    if (config == QStringLiteral("race-preparing") || config == QStringLiteral("race-idle")) {
        retryInventoryRace(config == QStringLiteral("race-idle"));
        return 0;
    }
    if (config == QStringLiteral("initial-wait")) {
        deferInitialCatalogRead();
        return 0;
    }
    if (config == QStringLiteral("retain-detail")) {
        retainOpenDetail();
        return 0;
    }
    const QString originalClient = client;
    if (config == QStringLiteral("missing"))
        client = originalClient + QStringLiteral(".not-found");
    EmberBSDBackend backend;
    checkRequest(backend, 1, config == QStringLiteral("ok"));
    client = originalClient;
    config = QStringLiteral("ok");
    qputenv("EMBER_DISCOVER_TEST_CASE", config.toUtf8());
    checkRequest(backend, 2, true);
    return 0;
}
"""


def method(source, name, owner="EmberBSDBackend"):
    start = re.search(rf"(?m)^.*\b{owner}::{name}\(", source).start()
    opening = source.index("{", start)
    depth = 0
    for pos in range(opening, len(source)):
        if source[pos] == "{":
            depth += 1
        elif source[pos] == "}":
            depth -= 1
            if depth == 0:
                return source[start:pos + 1]
    raise ValueError(f"Unclosed method: {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--qt-prefix", type=Path, required=True)
    parser.add_argument("--source", type=Path, default=SOURCE)
    args = parser.parse_args()
    source = args.source.read_text()
    apply_catalog = method(source, "applyCatalog")
    signature = apply_catalog[:apply_catalog.index("{")].strip()
    stubs = STUBS.replace("// APPLY_CATALOG_DECLARATION", signature.replace("EmberBSDBackend::", "") + ";")
    resource = args.source.with_name("EmberBSDResource.cpp").read_text()
    header = args.source.with_name("EmberBSDResource.h").read_text()
    metadata = re.search(r"(?ms)^    struct Metadata \{.*?^    \};", header).group()
    stubs = stubs.replace("    // METADATA_DECLARATION", metadata)
    resource_methods = tuple(method(resource, name, "EmberBSDResource")
                             for name in ("catalogKey", "updateFrom", "invalidate"))
    check = method(source, "checkForUpdates").replace('QStringLiteral("/usr/pkg/bin/pkexec")', "client")
    reload = method(source, "reload").replace('    process->start(client,', '    ++catalogReads;\n    process->start(client,')
    methods = "\n\n".join((reload, apply_catalog, method(source, "completePending"),
                           method(source, "searchCatalog"), method(source, "refreshCatalogState"),
                           method(source, "requestCatalogReload"), method(source, "scheduleCatalogReload"),
                           method(source, "installFinished"), method(source, "catalogUpdateBusy"), check, *resource_methods))
    with tempfile.TemporaryDirectory(prefix="ember-discover-catalog-") as temp:
        root = Path(temp)
        (root / "main.cpp").write_text(stubs + methods + MAIN)
        (root / "CMakeLists.txt").write_text(CMAKE)
        fixture = root / "ember-update"
        fixture.write_text(CLIENT)
        fixture.chmod(0o755)
        build = root / "build"
        qt_config = args.qt_prefix / "lib" / "cmake" / "Qt6"
        if not (qt_config / "Qt6Config.cmake").is_file():
            parser.error("--qt-prefix must point to a native Qt SDK")
        qt_options = ["-DCMAKE_PREFIX_PATH=" + str(args.qt_prefix), "-DQt6_DIR=" + str(qt_config)]
        subprocess.run(["cmake", "-S", str(root), "-B", str(build), *qt_options],
                       check=True, stdout=subprocess.DEVNULL)
        subprocess.run(["cmake", "--build", str(build)], check=True,
                       stdout=subprocess.DEVNULL)
        failed = False
        for case in ("ok", "missing", "error", "hang", "late-finished", "shared-state", "late-check", "retain-detail",
                     "race-preparing", "race-idle", "initial-wait"):
            result = subprocess.run([build / "check-catalog", fixture, case],
                                    capture_output=True, text=True, timeout=8)
            if result.returncode:
                print(f"FAIL: {case}: {result.stderr.strip()}", file=sys.stderr)
                failed = True
            else:
                print(f"PASS: {case}, pending search completion and next reload")
        return int(failed)


if __name__ == "__main__":
    sys.exit(main())
