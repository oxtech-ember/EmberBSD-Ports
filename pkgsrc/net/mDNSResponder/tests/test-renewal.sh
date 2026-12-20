#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
# Run as root on a quiet test VM after the initial announcements.
set -eu

ifname=${1:?test interface}
address=${2:?configured test IPv6 address}
log=/var/log/messages
pid=$(cat /var/run/mdnsd/mdnsd.pid)
kill -0 "$pid"
ifconfig "$ifname" inet6 | grep -F "inet6 $address/" >/dev/null

# Change just the preferred lifetime. The address must stay registered.
start=$(wc -l < "$log")
ifconfig "$ifname" inet6 "$address" pltime 3600
sleep 3
kill -0 "$pid"
if sed -n "$((start + 1)),\$p" "$log" |
    grep -E 'mDNSResponder: .*([Rr]epresentative of InterfaceID|AdvertiseInterface:|\[[QA]\()'; then
	echo "Unexpected announcement or packet trace during renewal" >&2
	exit 1
fi
