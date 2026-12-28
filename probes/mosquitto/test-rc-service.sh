#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Exercise the installed pkgsrc rc.d file as root in a disposable VM.
set -eu
umask 077
[ "$(id -u)" -eq 0 ] || { echo 'Run this check as root.' >&2; exit 2; }
[ "$#" -eq 3 ] || {
    echo 'Usage: test-rc-service.sh PREFIX INSTALLED_RC_SCRIPT NEW_WORK' >&2; exit 2;
}
prefix=$1
rcscript=$2
work=$3
for path in "$prefix" "$rcscript" "$work"; do
    case "$path" in /*) ;; *) echo 'Use absolute paths.' >&2; exit 2 ;; esac
    case "$path" in *[!a-zA-Z0-9_./-]*) echo 'Use simple paths.' >&2; exit 2 ;; esac
done
[ -x "$rcscript" ] && [ ! -L "$rcscript" ] || {
    echo 'Expected the executable installed rc.d file, not a copied template.' >&2; exit 2
}
for file in sbin/mosquitto bin/mosquitto_pub bin/mosquitto_sub bin/mosquitto_passwd; do
    [ -x "$prefix/$file" ] || { echo "Missing installed program: $file" >&2; exit 2; }
done
id mosquitto >/dev/null 2>&1 || { echo 'Package service user is missing.' >&2; exit 2; }
pidfile=/var/run/mosquitto/mosquitto.pid
[ ! -e "$pidfile" ] && [ ! -L "$pidfile" ] || {
    echo 'Mosquitto pidfile already exists; refusing to touch a service.' >&2; exit 2
}
config=$prefix/etc/mosquitto.conf
cmp "$rcscript" "$prefix/share/examples/rc.d/mosquitto" || exit 2
[ ! -e /etc/rc.conf.d/mosquitto ] || exit 2
[ ! -L "$config" ] || exit 2
[ -d "$(dirname "$config")" ] || { echo 'Package config directory is missing.' >&2; exit 2; }
[ ! -e "$work" ] || { echo 'Use a new work directory.' >&2; exit 2; }
mkdir "$work"
chmod 755 "$work"
mkdir "$work/data"
chmod 700 "$work/data"
service_user=mosquitto
service_group=$(id -gn "$service_user")
chown "$service_user:$service_group" "$work/data"
port=${MQTT_RC_TEST_PORT:-28885}
case "$port" in ''|*[!0-9]*) exit 2 ;; esac
[ "$port" -ge 1024 ] && [ "$port" -le 65535 ] || exit 2
if [ -e "$config" ]; then
    [ -f "$config" ] && [ ! -L "$config" ] || {
        echo 'Refusing to replace a non-regular package config.' >&2; exit 2
    }
    mkdir -m 700 "$work/backup"
    cp -p "$config" "$work/backup/config"
    config_existed=yes
else
    config_existed=no
fi
owned_pid=
restore()
{
    if [ -n "$owned_pid" ] && kill -0 "$owned_pid" 2>/dev/null; then
        rc onestop >> "$work/cleanup.log" 2>&1 || :
    fi
    if [ "$config_existed" = yes ]; then
        cp -p "$work/backup/config" "$config"
    else
        rm -f "$config"
    fi
}
rc()
{
    env -i HOME="$work" PATH=/usr/bin:/usr/sbin:/bin:/sbin LC_ALL=C \
        _rc_conf_loaded=true mosquitto=YES "$rcscript" "$1"
}
trap restore EXIT
trap 'exit 130' INT
trap 'exit 143' HUP TERM
pass()
{
    printf 'PASS: %s\n' "$1" | tee -a "$work/results.txt"
}
"$prefix/bin/mosquitto_passwd" -b -c "$work/data/passwords" service fixture-service
chown "$service_user:$service_group" "$work/data/passwords"
chmod 600 "$work/data/passwords"
cat > "$config" <<EOF
pid_file $pidfile
listener $port 127.0.0.1
allow_anonymous false
password_file $work/data/passwords
persistence true
persistence_location $work/data/
log_dest file $work/data/broker.log
log_type all
EOF
chmod 644 "$config"
require_stopped()
{
    if kill -0 "$1" 2>/dev/null; then
        echo "Owned broker PID $1 is still running." >&2
        exit 1
    fi
}
ready()
{
    attempt=0
    until [ -s "$pidfile" ] && rc status > "$work/status.log" 2>&1; do
        [ "$attempt" -lt 10 ] || { echo 'Installed rc.d service did not start.' >&2; return 1; }
        attempt=$((attempt + 1))
        sleep 1
    done
    owned_pid=$(cat "$pidfile")
    case "$owned_pid" in ''|*[!0-9]*) return 1 ;; esac
    kill -0 "$owned_pid"
}
rc start > "$work/start.log" 2>&1
ready
first_pid=$owned_pid
pass 'installed package rc.d start and status'
"$prefix/bin/mosquitto_pub" -h 127.0.0.1 -p "$port" -V mqttv5 \
    -u service -P fixture-service -q 1 -t ember/service/state -m restored -r
actual=$("$prefix/bin/mosquitto_sub" -h 127.0.0.1 -p "$port" -V mqttv5 \
    -u service -P fixture-service -t ember/service/state -C 1 -W 5)
[ "$actual" = restored ]
pass 'authenticated MQTT through installed rc.d service'
rc restart > "$work/restart.log" 2>&1
ready
[ "$first_pid" != "$owned_pid" ]
require_stopped "$first_pid"
[ -s "$work/data/mosquitto.db" ]
actual=$("$prefix/bin/mosquitto_sub" -h 127.0.0.1 -p "$port" -V mqttv5 \
    -u service -P fixture-service -t ember/service/state -C 1 -W 5)
[ "$actual" = restored ]
pass 'installed rc.d restart restores retained state'
rc stop > "$work/stop.log" 2>&1
require_stopped "$owned_pid"
if rc status > "$work/stopped-status.log" 2>&1; then
    echo 'Stopped service still reports running.' >&2; exit 1
fi
owned_pid=
pass 'installed rc.d stop and stopped status'
echo "Installed rc.d lifecycle passed: $work/results.txt"
