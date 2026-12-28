#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
set -eu

TEST_DIR=$(CDPATH= cd "$(dirname "$0")" && pwd)
PKG_ROOT=${PKG_ROOT:-/usr/pkg}
NODE=${NODE:-$PKG_ROOT/bin/node}
PYTHON=${PYTHON:-$PKG_ROOT/bin/python3.15}
MODULE_ROOT=${MODULE_ROOT:-$PKG_ROOT/lib/node_modules}
APP_DIR=${Z2M_APP:-$MODULE_ROOT/zigbee2mqtt}
APP_CLI=${Z2M_CLI:-$PKG_ROOT/bin/zigbee2mqtt}
SERIALPORT_MODULE=${SERIALPORT_MODULE:-$MODULE_ROOT/@serialport/bindings-cpp}
UNIX_DGRAM_MODULE=${UNIX_DGRAM_MODULE:-$MODULE_ROOT/unix-dgram}

if [ ! -x "$NODE" ]; then
    echo "Node executable not found: $NODE" >&2
    exit 1
fi
if [ "$(id -un)" != nobody ]; then
    echo "Run this target VM check as nobody" >&2
    exit 1
fi
if [ ! -f "$APP_DIR/cli.js" ] || [ ! -x "$APP_CLI" ]; then
    echo "Installed Zigbee2MQTT package or CLI not found under: $APP_DIR" >&2
    exit 1
fi

umask 077
TMPDIR=${TEST_TMPDIR:-/tmp}
export TMPDIR
work=$(mktemp -d "$TMPDIR/zigbee2mqtt-smoke.XXXXXX")
cleanup() {
    status=$?
    if [ "$status" -eq 0 ] && [ "${KEEP_WORK:-0}" != 1 ]; then
        rm -rf "$work"
    else
        echo "Smoke-test files retained at $work" >&2
    fi
}
trap cleanup 0

NODE_PATH=$MODULE_ROOT
PATH=$PKG_ROOT/bin:$PATH
export NODE_PATH PATH SERIALPORT_MODULE UNIX_DGRAM_MODULE

echo "Node: $("$NODE" -v)"
echo "Platform: $("$NODE" -p 'process.platform + "/" + process.arch')"
"$NODE" "$TEST_DIR/compatibility-smoke.cjs"
"$NODE" "$TEST_DIR/mqtt-loopback.cjs" "$PKG_ROOT/sbin/mosquitto" "$work"
"$NODE" "$TEST_DIR/check-unix-dgram.cjs"
"$NODE" "$TEST_DIR/check-serial-list.cjs"
"$NODE" "$TEST_DIR/onboarding.mjs" "$APP_DIR" "$work/onboarding" "$APP_CLI"

"$NODE" "$TEST_DIR/check-unix-read-race.cjs" "$SERIALPORT_MODULE"
for delay in 0 250 0 1; do
    "$PYTHON" "$TEST_DIR/pty-exchange.py" "$NODE" \
        "$TEST_DIR/check-serial-pty.cjs" "$SERIALPORT_MODULE" "$delay"
done

echo "PASS all installed-package smoke checks"
