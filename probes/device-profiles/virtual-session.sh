#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Exercise a Plasma shell as an unprivileged user on a software-rendered Wayland output.
# Run in a disposable guest, with dbus-uuidgen --ensure already done.
set -eu
export PATH=/usr/pkg/bin:/usr/pkg/sbin:/usr/pkg/qt6/bin:/usr/X11R7/bin:/bin:/sbin:/usr/bin:/usr/sbin

stop_clients()
{
    trap - EXIT
    for pid in ${wifi-} ${shell_pid-} ${activity-}; do
        kill "$pid" 2>/dev/null || :
    done
    wait
}

check_shell()
{
    export QT_QPA_PLATFORM=wayland GDK_BACKEND=wayland
    dbus-update-activation-environment WAYLAND_DISPLAY XDG_CURRENT_DESKTOP QT_QPA_PLATFORM
    /usr/pkg/libexec/kactivitymanagerd >activity.log 2>&1 &
    activity=$!
    trap stop_clients EXIT
    attempt=0
    while [ "$attempt" -lt 25 ]; do
        attempt=$((attempt + 1))
        if qdbus org.kde.ActivityManager /ActivityManager/Activities \
            org.kde.ActivityManager.Activities.CurrentActivity >activity.txt 2>query.err &&
            grep -Eq '^[a-f0-9-]{36}$' activity.txt &&
            ! grep -qx 00000000-0000-0000-0000-000000000000 activity.txt; then
            break
        fi
        [ "$attempt" -lt 25 ] || exit 1
        sleep 1
    done

    plasmashell --no-respawn --shell-plugin "$PLASMA_DEFAULT_SHELL" >shell.log 2>&1 &
    shell_pid=$!
    attempt=0
    while [ "$attempt" -lt 45 ]; do
        attempt=$((attempt + 1))
        if qdbus org.kde.plasmashell /PlasmaShell org.freedesktop.DBus.Properties.Get \
            org.kde.PlasmaShell shell >shell.txt 2>query.err &&
            grep -Fxq "$PLASMA_DEFAULT_SHELL" shell.txt; then
            break
        fi
        kill -0 "$shell_pid" && [ "$attempt" -lt 45 ] || exit 1
        sleep 1
    done
    # The shell registers on D-Bus before it creates the first desktop.
    case "$PLASMA_DEFAULT_SHELL" in
        org.kde.plasma.mobileshell) expected=org.kde.plasma.mobile.homescreen.folio ;;
        org.kde.plasma.bigscreen) expected=org.kde.bigscreen.homescreen ;;
        *) exit 2 ;;
    esac
    attempt=0
    while [ "$attempt" -lt 30 ]; do
        attempt=$((attempt + 1))
        if qdbus org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript \
            'var d = desktops(); print(d.length ? d[0].type : "loading");' >home.txt 2>query.err &&
            [ "$(cat home.txt)" = "$expected" ]; then
            break
        fi
        kill -0 "$shell_pid" && [ "$attempt" -lt 30 ] || exit 1
        sleep 1
    done
    echo "Home screen: $expected"
    ember-wifi --show >wifi.log 2>&1 &
    wifi=$!
    sleep 4
    kill -0 "$wifi"
    timeout 8 ember-wifi --show
    kill -0 "$shell_pid"
    if grep -Ei 'module .* is not installed|error when loading applet|QQmlApplicationEngine failed|Type .* unavailable|failed to load (component|applet|shell|qml)|QQmlComponent: Component is not ready' shell.log; then
        exit 1
    fi
    echo "PASS $PLASMA_DEFAULT_SHELL"
    touch ready
}

case "${1-}" in
    check) cd "$HOME"; check_shell; exit ;;
    mobile)
        export QT_QUICK_CONTROLS_STYLE=org.kde.breeze
        export PLASMA_PLATFORM=phone:handset QT_QUICK_CONTROLS_MOBILE=true
        export PLASMA_DEFAULT_SHELL=org.kde.plasma.mobileshell
        command -v plasma-keyboard
        set -- mobile
        ;;
    tv)
        unset QT_QUICK_CONTROLS_STYLE
        export PLASMA_PLATFORM=mediacenter QT_FILE_SELECTORS=mediacenter
        export PLASMA_DEFAULT_SHELL=org.kde.plasma.bigscreen
        set -- bigscreen
        ;;
    *) echo "usage: $0 mobile|tv" >&2; exit 2 ;;
esac

[ "$(id -u)" -ne 0 ] || exit 2
umask 077
case "$0" in /*) script=$0 ;; *) script=$PWD/$0 ;; esac
HOME=$(mktemp -d /tmp/plasma-virtual.XXXXXXXX)
export HOME
cleanup()
{
    # D-Bus activated services can still be closing their cache files.
    cd /
    rm -rf "$HOME" 2>/dev/null || { sleep 1; rm -rf "$HOME"; }
}
trap cleanup EXIT
cd "$HOME"
mkdir config cache data runtime
export XDG_CONFIG_HOME=$HOME/config XDG_DATA_HOME=$HOME/data
export XDG_CACHE_HOME=$HOME/cache XDG_RUNTIME_DIR=$HOME/runtime
export XDG_CONFIG_DIRS=$HOME/config/plasma-$1:/usr/pkg/etc/xdg:/etc/xdg
export XDG_DATA_DIRS=/usr/pkg/share:/usr/share
export XDG_CURRENT_DESKTOP=KDE XDG_SESSION_DESKTOP=plasma-$1 XDG_SESSION_TYPE=wayland
export QML_IMPORT_PATH=/usr/pkg/qt6/qml QT_PLUGIN_PATH=/usr/pkg/qt6/plugins
export QT_QPA_PLATFORMTHEME=KDE
export QT_QUICK_BACKEND=software LIBGL_ALWAYS_SOFTWARE=1
export LC_ALL=en_US.UTF-8 LD_BIND_NOW=1
unset DISPLAY WAYLAND_DISPLAY WAYLAND_SOCKET DBUS_SESSION_BUS_ADDRESS
QT_QPA_PLATFORM=offscreen "plasma-$1-envmanager" --apply-settings
if [ "$1" = mobile ]; then
    [ "$(kreadconfig6 --file kwinrc --group Wayland --key VirtualKeyboardEnabled)" = true ]
fi
export WLR_BACKENDS=headless WLR_HEADLESS_OUTPUTS=1 WLR_RENDERER=pixman
export WLR_LIBINPUT_NO_DEVICES=1
export PROBE=$script
cat >start <<'EOF'
#!/bin/sh
/bin/sh "$PROBE" check
EOF
chmod 700 start
if ! timeout -k 3 135 dbus-run-session -- labwc -C "$XDG_CONFIG_HOME" -S "$HOME/start" >wayland.log 2>&1 || [ ! -f ready ]; then
    for file in query.err activity.txt shell.txt home.txt activity.log shell.log wifi.log wayland.log; do
        if [ -s "$file" ]; then echo "$file"; tail -60 "$file"; fi
    done
    exit 1
fi
echo "PASS $PLASMA_DEFAULT_SHELL virtual session"
