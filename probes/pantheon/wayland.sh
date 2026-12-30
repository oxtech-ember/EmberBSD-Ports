#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Run as an ordinary user in a guest without a GPU.
set -eu

case ${1-} in
mutter|gala) compositor=$1 ;;
pantheon) compositor=gala ;;
*) echo "usage: $0 mutter|gala|pantheon /path/to/wayland-output" >&2; exit 2 ;;
esac
test "$#" -eq 2 && test -x "$2" || exit 2
test "$(id -u)" != 0 || { echo 'Use an unprivileged account' >&2; exit 2; }
if test "${PROBE_DBUS-}" != 1; then
    exec timeout -k 5 100 dbus-run-session -- env PROBE_DBUS=1 /bin/sh "$0" "$@"
fi

work=$(mktemp -d "${TMPDIR:-/tmp}/shell.XXXXXXXX")
pid=
cleanup() {
    if test -n "$pid"; then
        kill "$pid" 2>/dev/null || :
        wait "$pid" 2>/dev/null || :
    fi
    rm -rf "$work"
}
trap cleanup EXIT
trap 'exit 1' INT TERM HUP
unset DISPLAY WAYLAND_DISPLAY WAYLAND_SOCKET SWAYSOCK
export HOME=$work XDG_RUNTIME_DIR=$work/run XDG_CONFIG_HOME=$work/config
export XDG_CACHE_HOME=$work/cache XDG_DATA_HOME=$work/data
export GSK_RENDERER=cairo
unset SESSION_MANAGER
export GSETTINGS_BACKEND=memory GDK_BACKEND=wayland LIBGL_ALWAYS_SOFTWARE=1
export XDG_CONFIG_DIRS=/usr/pkg/etc/xdg:/etc/xdg XDG_DATA_DIRS=/usr/pkg/share:/usr/share
export XKB_CONFIG_ROOT=/usr/pkg/share/X11/xkb WAYLAND_DISPLAY=wayland-probe
mkdir -m 700 "$XDG_RUNTIME_DIR" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME" "$XDG_DATA_HOME"

"$compositor" --wayland --headless --virtual-monitor=1280x800 \
    --wayland-display="$WAYLAND_DISPLAY" >"$work/session.log" 2>&1 &
pid=$!
i=0
while ! test -S "$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY"; do
    if ! kill -0 "$pid" 2>/dev/null || test "$i" -ge 30; then
        cat "$work/session.log" >&2
        exit 1
    fi
    sleep 1
    i=$((i + 1))
done
if ! "$2" || ! kill -0 "$pid" 2>/dev/null; then
    cat "$work/session.log" >&2
    exit 1
fi
test "$1" = pantheon || exit 0

# Gala starts its managed clients using io.elementary.desktop.wm.shell.
owner() {
    gdbus call --session --dest org.freedesktop.DBus --object-path /org/freedesktop/DBus \
        --method org.freedesktop.DBus.GetNameOwner "$1"
}
for app in dock wingpanel; do
    name=io.elementary.$app
    i=0
    until owner "$name" >"$work/$app.owner" 2>/dev/null &&
        gdbus introspect --session --dest "$name" --object-path "/io/elementary/$app" \
            >"$work/$app.api" 2>&1 && grep -Fq org.gtk.Application "$work/$app.api"; do
        if ! kill -0 "$pid" 2>/dev/null || test "$i" -ge 15; then
            echo "Gala did not start $name" >&2
            cat "$work/session.log" >&2
            exit 1
        fi
        sleep 1
        i=$((i + 1))
    done
    echo "Started $name"
done

gdbus call --session --dest io.elementary.dock --object-path /io/elementary/dock \
    --method io.elementary.dock.items.ListLaunchers >/dev/null
gdbus introspect --session --dest io.elementary.gala.WingpanelInterface \
    --object-path /io/elementary/gala/WingpanelInterface >"$work/plugin.api" ||
    { cat "$work/session.log" >&2; exit 1; }
grep -Fq 'interface io.elementary.gala.WingpanelInterface' "$work/plugin.api"
"$2"
for app in dock wingpanel; do
    current=$(owner "io.elementary.$app")
    test "$current" = "$(cat "$work/$app.owner")"
done
kill -0 "$pid"
echo "Gala, Wingpanel and Dock share the Wayland session"
