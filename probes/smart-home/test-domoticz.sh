#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Run on an isolated loopback interface as an unprivileged user.
set -eu

PREFIX=${PREFIX:-/usr/pkg}
PYTHON=${PYTHON:-$PREFIX/bin/python3.15}
CURL=${CURL:-$PREFIX/bin/curl}
BIN=$PREFIX/bin/domoticz
PORT=${DOMOTICZ_TEST_PORT:-18080}
BASE=http://127.0.0.1:$PORT
TEST_MQTT_HOST=127.0.0.1
case $#:${1-} in
0:) MQTT_PORT=18883 ;;
2:--home-assistant) MQTT_PORT=$2 ;;
*) echo "usage: $0 [--home-assistant MQTT_PORT]" >&2; exit 2 ;;
esac

case $PORT in ''|*[!0-9]*) echo "invalid DOMOTICZ_TEST_PORT" >&2; exit 2 ;; esac
if [ "$PORT" -lt 1024 ] || [ "$PORT" -gt 49151 ]; then
	echo "DOMOTICZ_TEST_PORT must be between 1024 and 49151" >&2
	exit 2
fi
if [ ! -x "$BIN" ] || [ ! -x "$CURL" ] || [ ! -x "$PYTHON" ]; then
	echo "required executable missing: $BIN, $CURL, or $PYTHON" >&2
	exit 2
fi
unset PYTHONOPTIMIZE PYTHONPATH PYTHONHOME
export NO_PROXY=127.0.0.1 no_proxy=127.0.0.1
# Refuse to configure a service that is already using the test port.
"$PYTHON" -I - "$PORT" "$MQTT_PORT" "${1-}" <<'PYTHON'
import socket, sys
ports = sys.argv[1:3] if not sys.argv[3] else sys.argv[1:2]
for port in ports:
    with socket.socket() as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("127.0.0.1", int(port)))
        sock.listen(1)
PYTHON
DOMOTICZ_TEST_USERNAME=fixture
DOMOTICZ_TEST_PASSWORD=$("$PYTHON" -c "import secrets;print(secrets.token_hex(18))")
export DOMOTICZ_TEST_USERNAME DOMOTICZ_TEST_PASSWORD
umask 077
TMP=$(mktemp -d /tmp/domoticz-test.XXXXXX)
DATA=$TMP/userdata
LOG=$TMP/domoticz.log
AUTH=$TMP/session.cookies
PID=
BROKER=
mkdir -p "$DATA/scripts/lua" "$DATA/scripts/python"

cleanup() {
	if [ -n "$PID" ]; then
		kill "$PID" 2>/dev/null || :
		wait "$PID" 2>/dev/null || :
	fi
	if [ -n "$BROKER" ]; then kill "$BROKER" 2>/dev/null || :; wait "$BROKER" 2>/dev/null || :; fi
	rm -rf "$TMP"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM

# Use the application's first-run wizard and login flow with a disposable account.
"$PYTHON" - "$TMP" <<'PYTHON'
import base64, hashlib, os, pathlib, sys, urllib.parse
root = pathlib.Path(sys.argv[1])
user = base64.b64encode(os.environ["DOMOTICZ_TEST_USERNAME"].encode())
(root / "user").write_text(urllib.parse.quote_from_bytes(user, safe=""))
(root / "pass").write_text(hashlib.md5(os.environ["DOMOTICZ_TEST_PASSWORD"].encode()).hexdigest())
PYTHON
unset DOMOTICZ_TEST_PASSWORD
login() {
	"$CURL" -fsS --cookie-jar "$AUTH" -F "username=<$TMP/user" -F "password=<$TMP/pass" \
	    -F rememberme=false "$BASE/json.htm?type=command&param=logincheck" | \
	    "$PYTHON" -c 'import json,sys; assert json.load(sys.stdin)["status"]=="OK"'
	api 'type=command&param=getauth' | \
	    "$PYTHON" -c 'import json,os,sys; d=json.load(sys.stdin); assert d.get("user")==os.environ["DOMOTICZ_TEST_USERNAME"] and int(d["rights"])==2'
}
api() { "$CURL" --silent --show-error --fail --cookie "$AUTH" "$BASE/json.htm?$1"; }
public_api() { "$CURL" --silent --show-error --fail "$BASE/json.htm?$1"; }
check_json_ok() {
	"$PYTHON" -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("status")=="OK" else 1)' <<EOF
$1
EOF
}
start_server() {
	DOMOTICZ_USERDATA="$DATA" "$BIN" -sslwww 0 \
		-www "$PORT" -wwwbind 127.0.0.1 -nomdns >"$LOG" 2>&1 &
	PID=$!
	i=0
	while [ "$i" -lt 45 ]; do
		if public_api 'type=command&param=getversion' >/dev/null 2>&1 && kill -0 "$PID" 2>/dev/null; then return 0; fi
		if ! kill -0 "$PID" 2>/dev/null; then echo "Domoticz exited during startup" >&2; return 1; fi
		i=$((i + 1)); sleep 1
	done
	echo "Domoticz API did not become ready" >&2
	return 1
}
stop_server() {
	kill "$PID"
	wait "$PID" 2>/dev/null || :
	PID=
}
assert_device() {
	api 'type=command&param=getdevices&filter=all&order=Name' | \
	"$PYTHON" -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if any(x.get("Name")=="Test virtual sensor" for x in d.get("result",[])) else 1)'
}

start_server
"$CURL" --silent --show-error --fail "$BASE/" -o "$TMP/index.html"
"$PYTHON" - "$TMP/index.html" <<'PY'
import sys
s=open(sys.argv[1], errors='replace').read()
assert '<html' in s.lower(), 'root page did not return HTML'
PY
echo "PASS: loopback startup, unauthenticated version API, and HTML"

# Fresh databases may require the setup wizard. It accepts the MD5 value used
# by the upstream UI. Authenticate with the disposable account.
if public_api 'type=command&param=getsetuprequired' | \
	"$PYTHON" -c 'import json,sys; sys.exit(0 if json.load(sys.stdin).get("SetupRequired") else 1)'; then
	"$CURL" --silent --show-error --fail --get "$BASE/json.htm" \
		--data-urlencode 'type=command' --data-urlencode 'param=setupwizardcreateadmin' \
		--data-urlencode "username=$DOMOTICZ_TEST_USERNAME" --data-urlencode "password@$TMP/pass" | \
	"$PYTHON" -c 'import json,sys; d=json.load(sys.stdin); sys.exit(0 if d.get("status")=="OK" else 1)'
fi
login
echo "PASS: authenticated API access"

# Dummy hardware type 15 is the upstream HTYPE_Dummy enum. Create a mapped
# virtual sensor through the same API used by Domoticz UI/integration tests.
HW=$($CURL --silent --show-error --fail --cookie "$AUTH" --get "$BASE/json.htm" \
	--data-urlencode 'type=command' --data-urlencode 'param=addhardware' \
	--data-urlencode 'htype=15' --data-urlencode 'name=Test dummy' \
	--data-urlencode 'enabled=true' --data-urlencode 'datatimeout=0')
HWIDX=$(printf '%s' "$HW" | "$PYTHON" -c 'import json,sys; d=json.load(sys.stdin); assert d.get("status")=="OK"; print(d["idx"])')
VDEV=$($CURL --silent --show-error --fail --cookie "$AUTH" --get "$BASE/json.htm" \
	--data-urlencode 'type=command' --data-urlencode 'param=createdevice' \
	--data-urlencode "idx=$HWIDX" --data-urlencode 'sensorname=Test virtual sensor' \
	--data-urlencode 'sensormappedtype=0x5001')
check_json_ok "$VDEV" || { echo "virtual sensor creation failed: $VDEV" >&2; exit 1; }
assert_device
echo "PASS: Dummy hardware and virtual sensor created"

# These are upstream time-event conventions. Wait up to 75 seconds for the
# next minute tick and require both runtime markers in the application log.
cat >"$DATA/scripts/lua/script_time_test.lua" <<'LUA'
print('TEST_LUA_EXECUTED')
commandArray = {}
return commandArray
LUA
cat >"$DATA/scripts/python/script_time_test.py" <<'PYTHON'
import DomoticzEvents as DE
DE.Log("TEST_PYTHON_EXECUTED")
PYTHON
i=0
while [ "$i" -lt 75 ]; do
	if grep 'TEST_LUA_EXECUTED' "$LOG" >/dev/null 2>&1 && grep 'TEST_PYTHON_EXECUTED' "$LOG" >/dev/null 2>&1; then break; fi
	i=$((i + 1)); sleep 1
done
if ! grep 'TEST_LUA_EXECUTED' "$LOG" >/dev/null 2>&1 || ! grep 'TEST_PYTHON_EXECUTED' "$LOG" >/dev/null 2>&1; then
	echo "Lua/Python event marker missing" >&2
	exit 1
fi
echo "PASS: Lua and Python time events"

stop_server
start_server
login
assert_device
echo "PASS: virtual sensor persisted across restart"

if [ "$#" -eq 0 ]; then
	"$PREFIX/sbin/mosquitto" -p "$MQTT_PORT" -v >"$TMP/broker" 2>&1 &
	BROKER=$!
	sleep 1
	kill -0 "$BROKER"
fi
MQ=$($CURL --silent --show-error --fail --cookie "$AUTH" --get "$BASE/json.htm" \
		--data-urlencode 'type=command' --data-urlencode 'param=addhardware' \
		--data-urlencode 'htype=43' --data-urlencode 'Mode1=1' --data-urlencode 'Mode2=0' \
		--data-urlencode 'extra=;domoticz/in;domoticz/out' --data-urlencode 'name=Test MQTT gateway' \
		--data-urlencode 'enabled=true' --data-urlencode "address=$TEST_MQTT_HOST" \
		--data-urlencode "port=$MQTT_PORT" --data-urlencode 'datatimeout=0')
check_json_ok "$MQ" || { echo "MQTT hardware setup failed: $MQ" >&2; exit 1; }

DEV=$(api 'type=command&param=getdevices&filter=all' | "$PYTHON" -c 'import json,sys; print(int(next(x for x in json.load(sys.stdin)["result"] if x["Name"]=="Test virtual sensor")["idx"]))')
i=0
while [ "$i" -lt 30 ]; do
    printf '{"command":"udevice","idx":%d,"nvalue":0,"svalue":"23.4"}' "$DEV" |
        "$PREFIX/bin/mosquitto_pub" -h "$TEST_MQTT_HOST" -p "$MQTT_PORT" -t domoticz/in -s
    sleep 1
    if api "type=command&param=getdevices&rid=$DEV" | "$PYTHON" -c 'import json,sys; sys.exit(0 if json.load(sys.stdin)["result"][0].get("Temp")==23.4 else 1)'; then
        echo 'PASS: MQTT update reached the sensor API'
        if [ "${1-}" = --home-assistant ]; then
            "$PYTHON" -IB "$(dirname "$0")/sensor-route.py" "$MQTT_PORT" "$DEV" "$BASE" "$AUTH" "$CURL"
        fi
        exit 0
    fi
    i=$((i+1))
done
echo "MQTT update did not reach the sensor API" >&2
exit 1
