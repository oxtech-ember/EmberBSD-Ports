// SPDX-License-Identifier: BSD-2-Clause
// Check the public workspace library under a compositor without KDE output order.
#include <QGuiApplication>
#include <QScreen>
#include <QDebug>
#include <outputorderwatcher.h>

int main(int argc, char **argv)
{
    QGuiApplication app(argc, argv);
    OutputOrderWatcher watcher(&app);
    QStringList names;
    const auto screens = app.screens();
    for (const QScreen *screen : screens) {
        if (!screen->name().isEmpty()) {
            names.append(screen->name());
        }
    }
    const auto order = watcher.outputOrder();
    qInfo() << "Qt outputs" << names << "Plasma order" << order;
    return names.size() != 2 || order != names;
}
