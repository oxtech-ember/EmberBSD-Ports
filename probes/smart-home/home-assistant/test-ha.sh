#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Run after package installation as an unprivileged user. Uses loopback only.
set -eu

case $#:${1-} in
0:|1:--smart-home) ;;
*) echo "usage: $0 [--smart-home]" >&2; exit 2 ;;
esac

PREFIX=${PREFIX:-/usr/pkg}
HASS=${HASS:-$PREFIX/bin/hass}
PYTHON=${PYTHON:-$PREFIX/bin/python3.15}
PORT=8123
MQTT_PORT=${HA_PROBE_MQTT_PORT:-18883}
MOSQUITTO=${MOSQUITTO:-$PREFIX/sbin/mosquitto}
BASE=http://127.0.0.1:$PORT

case $MQTT_PORT in ''|*[!0-9]*) echo "invalid MQTT probe port" >&2; exit 2 ;; esac
if [ "$MQTT_PORT" -lt 1024 ] || [ "$MQTT_PORT" -gt 65535 ]; then
	echo "MQTT probe port must be between 1024 and 65535" >&2
	exit 2
fi
if [ "$(id -u)" -eq 0 ]; then
	echo "run this probe as an unprivileged user" >&2
	exit 2
fi
if [ ! -x "$HASS" ] || [ ! -x "$PYTHON" ]; then
	echo "Home Assistant or Python 3.15 is missing" >&2
	exit 2
fi
unset PYTHONPATH PYTHONHOME PYTHONOPTIMIZE
export HOME=${HOME:-/tmp}
export PATH=$PREFIX/bin:$PREFIX/sbin:/bin:/sbin:/usr/bin:/usr/sbin
export PYTHONDONTWRITEBYTECODE=1 NO_PROXY=127.0.0.1 no_proxy=127.0.0.1
umask 077
TMP=$(mktemp -d "${TMPDIR:-/tmp}/ha-probe.XXXXXX")
HOME=$TMP/home
export HOME
mkdir -p "$HOME"
CONFIG=$TMP/config
LOG=$TMP/home-assistant.log
TOKEN=$TMP/access-token
PID=
BROKER_PID=
mkdir -p "$CONFIG"

cleanup_process() {
	proc_pid=$1
	[ -n "$proc_pid" ] || return 0
	kill -TERM "$proc_pid" 2>/dev/null || :
	i=0
	while kill -0 "$proc_pid" 2>/dev/null && [ "$i" -lt 10 ]; do
		sleep 1
		i=$((i + 1))
	done
	kill -KILL "$proc_pid" 2>/dev/null || :
	wait "$proc_pid" 2>/dev/null || :
}
cleanup() {
	if [ "$?" -ne 0 ] && [ -s "$LOG" ]; then
		# Report missing imports without exposing configuration or credentials.
		"$PYTHON" -B - "$LOG" <<'PYEND'
import re, sys
with open(sys.argv[1], errors="replace") as log:
    text = log.read()
for name in sorted(set(re.findall(r"No module named '([A-Za-z_][A-Za-z_.0-9]*)'", text))):
    print("Missing module", name)
for error in sorted(set(re.findall(r"(?m)^([A-Za-z_.]+(?:Exception|Error)):", text))):
    print("Startup error", error)
PYEND
	fi
	cleanup_process "$PID"
	cleanup_process "$BROKER_PID"
	rm -rf "$TMP"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM

# Keep an automation fixture ready before Home Assistant writes its first-run files.
cat >"$CONFIG/automations.yaml" <<'YAML'
- id: emberbsd_ha_probe
  alias: EmberBSD HA probe
  triggers:
    - trigger: event
      event_type: emberbsd_ha_probe
      event_data:
        marker: fixture
  actions:
    - event: emberbsd_ha_probe_action
      event_data:
        marker: fixture
  mode: single
YAML
chmod 600 "$CONFIG/automations.yaml"

# Fail safely if another service already owns the probe ports.
if ! "$PYTHON" -B - "$PORT" <<'PY'
import socket, sys
with socket.socket() as sock:
    sock.bind(("127.0.0.1", int(sys.argv[1])))
PY
then
	echo "Home Assistant probe port is already in use" >&2
	exit 2
fi

MQTT_ENABLED=0
if [ -x "$MOSQUITTO" ]; then
	if "$PYTHON" -B - "$MQTT_PORT" <<'PY'
import socket, sys
with socket.socket() as sock:
    sock.bind(("127.0.0.1", int(sys.argv[1])))
PY
	then
		cat >"$TMP/mosquitto.conf" <<EOF_CONF
listener $MQTT_PORT 127.0.0.1
allow_anonymous true
persistence false
log_type error
EOF_CONF
		"$MOSQUITTO" -c "$TMP/mosquitto.conf" >"$TMP/mosquitto.log" 2>&1 &
		BROKER_PID=$!
		i=0
		while [ "$i" -lt 10 ]; do
			if "$PYTHON" -B - "$MQTT_PORT" <<'PY'
import socket, sys
with socket.create_connection(("127.0.0.1", int(sys.argv[1])), timeout=1):
    pass
PY
			then
				MQTT_ENABLED=1
				break
			fi
			if ! kill -0 "$BROKER_PID" 2>/dev/null; then
				echo "temporary Mosquitto broker exited during startup" >&2
				exit 1
			fi
			i=$((i + 1))
			sleep 1
		done
		if [ "$MQTT_ENABLED" -ne 1 ]; then
			echo "temporary Mosquitto broker did not become ready" >&2
			exit 1
		fi
	else
		echo "MQTT port is busy" >&2
		exit 1
	fi
else
	echo "Install Mosquitto for this check" >&2
	exit 1
fi

export HA_PROBE_BASE=$BASE HA_PROBE_CONFIG=$CONFIG HA_PROBE_TOKEN=$TOKEN
export HA_PROBE_MQTT_PORT=$MQTT_PORT

start_homeassistant() {
	"$HASS" -c "$CONFIG" >"$LOG" 2>&1 &
	PID=$!
	export HA_PROBE_PID=$PID
}
stop_homeassistant() {
	kill -TERM "$PID" || exit 1
	i=0
	while kill -0 "$PID" 2>/dev/null; do
		if [ "$i" -ge 60 ]; then
			echo "Home Assistant failed to stop" >&2
			exit 1
		fi
		sleep 1
		i=$((i + 1))
	done
	wait "$PID"
	PID=
}

start_homeassistant
"$PYTHON" -B "$(dirname "$0")/ha_probe.py" first
if ! kill -0 "$PID" 2>/dev/null; then
	echo "Home Assistant exited after the first-run checks" >&2
	exit 1
fi
stop_homeassistant
"$PYTHON" -B "$(dirname "$0")/ha_probe.py" database
# Load the MQTT rule only after the integration has a broker entry.
if [ "${1-}" = --smart-home ]; then
	cat >>"$CONFIG/automations.yaml" <<'YAML'
- id: emberbsd_temperature
  alias: EmberBSD temperature
  triggers:
    - trigger: mqtt
      topic: domoticz/out
  conditions:
    - condition: template
      value_template: "{{ trigger.payload_json.name == 'Test virtual sensor' }}"
  actions:
    - action: mqtt.publish
      data:
        topic: emberbsd/temperature
        payload: "{{ trigger.payload_json.idx }}:{{ trigger.payload_json.svalue1 }}"
YAML
fi
start_homeassistant
"$PYTHON" -B "$(dirname "$0")/ha_probe.py" restart
if [ "${1-}" = --smart-home ]; then
	/bin/sh "$(dirname "$0")/../test-domoticz.sh" --home-assistant "$MQTT_PORT"
fi
stop_homeassistant
"$PYTHON" -B "$(dirname "$0")/ha_probe.py" database
echo "CHECK-OK-HOMEASSISTANT"
