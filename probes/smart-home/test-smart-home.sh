#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Run in a disposable guest with the smart-home set and the radio simulator.
set -eu
cd "$(dirname "$0")"
if [ "$(id -u)" -ne 0 ] || [ ! -x /ot-rcp ]; then
    echo "Run as root in a fresh guest with /ot-rcp" >&2
    exit 2
fi

# Keep the controller checks unprivileged. Only the Thread test needs tun0.
su -m nobody -c '/bin/sh home-assistant/test-ha.sh --smart-home' &
controllers=$!
result=0
# The Thread probe sets up ptyfs for both serial checks.
/bin/sh openthread/otbr-network-check.sh || result=1
su -m nobody -c '/bin/sh zigbee2mqtt/run.sh' || result=1
wait "$controllers" || result=1
[ "$result" -eq 0 ] || exit 1
echo CHECK-OK-SMART-HOME
