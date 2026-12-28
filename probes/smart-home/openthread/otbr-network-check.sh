#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: AI-assisted.
set -eu

agent_pid=
rcp_pid=
state_dir=
tun_created=0
network_prefix=2001:db8:7:0::/64
service_id=44970

finish()
{
    status=$?
    trap - 0
    for pid in "$agent_pid" "$rcp_pid"; do
        if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
            kill -TERM "$pid" 2>/dev/null || :
            sleep 2
            kill -KILL "$pid" 2>/dev/null || :
        fi
    done
    if [ -n "$agent_pid" ]; then wait "$agent_pid" 2>/dev/null || :; fi
    if [ "$tun_created" -eq 1 ]; then
        ifconfig tun0 destroy 2>/dev/null || :
    fi
    if [ -n "$state_dir" ]; then
        case "$state_dir" in
            /tmp/otbr-network-state.*) rm -rf "$state_dir" ;;
            *) echo CHECK-OTBR-UNSAFE-STATE-PATH; status=1 ;;
        esac
    fi
    exit "$status"
}
trap finish 0

if [ "$(id -u)" -ne 0 ]; then
    echo CHECK-OTBR-ROOT-REQUIRED
    exit 1
fi
if ! test -x /usr/pkg/sbin/otbr-agent || ! test -x /usr/pkg/sbin/ot-ctl || ! test -x /ot-rcp; then
    echo CHECK-OTBR-REQUIRED-BINARIES-MISSING
    exit 1
fi
if pgrep -x otbr-agent >/dev/null 2>&1; then
    echo CHECK-OTBR-EXISTING-AGENT
    exit 1
fi
if ifconfig tun0 >/dev/null 2>&1; then
    echo CHECK-OTBR-EXISTING-TUN
    exit 1
fi

export LD_BIND_NOW=1
export LD_LIBRARY_PATH=/usr/pkg/lib:/usr/pkg/llvm/lib
umask 077
state_dir=$(mktemp -d /tmp/otbr-network-state.XXXXXX)
chmod 0700 "$state_dir"

ifconfig lo0 127.0.0.1 up
ifconfig lo0 inet6 ::1/128 alias
(cd /dev && sh MAKEDEV ptm tun0)
mount | grep -q " on /dev/pts " || mount -t ptyfs ptyfs /dev/pts
tun_created=1

start_agent()
{
    round=$1
    /usr/pkg/sbin/otbr-agent -s -d 4 --data-path "$state_dir" \
        -I tun0 -B lo0 --model-name "EmberBSD simulation" \
        "spinel+hdlc+forkpty:///ot-rcp?forkpty-arg=-l&forkpty-arg=/dev/null&forkpty-arg=1" \
        >/dev/null 2>&1 &
    agent_pid=$!
    sleep 8
    if ! kill -0 "$agent_pid" 2>/dev/null; then
        echo "CHECK-OTBR-AGENT-NOT-RUNNING round=${round}"
        return 1
    fi
    rcp_pid=$(pgrep -P "$agent_pid" 2>/dev/null || :)
    if [ -z "$rcp_pid" ]; then
        echo "CHECK-OTBR-RCP-CHILD-MISSING round=${round}"
        return 1
    fi
    echo "CHECK-OTBR-RCP-CHILD round=${round}"
}

stop_agent()
{
    old_agent=$agent_pid
    old_rcp=$rcp_pid
    kill -TERM "$old_agent"
    i=0
    while [ "$i" -lt 15 ]; do
        proc_state=$(ps -p "$old_agent" -o stat= 2>/dev/null || :)
        case "$proc_state" in ""|*Z*) break ;; esac
        sleep 1
        i=$((i + 1))
    done
    case "$proc_state" in
        ""|*Z*) ;;
        *) echo "CHECK-OTBR-STOP-TIMEOUT state=${proc_state}"; return 1 ;;
    esac
    wait "$old_agent" || :
    agent_pid=
    if kill -0 "$old_rcp" 2>/dev/null; then
        echo CHECK-OTBR-RCP-LEAK
        return 1
    fi
    rcp_pid=
    echo CHECK-OTBR-PROCESSES-STOPPED
}

ctl()
{
    /usr/pkg/sbin/ot-ctl -I tun0 "$@" >/dev/null 2>&1
}

ctl_done()
{
    reply=$(/usr/pkg/sbin/ot-ctl -I tun0 "$@" 2>&1 || :)
    case "$reply" in
        *Done*) return 0 ;;
        *) return 1 ;;
    esac
}

wait_for_leader()
{
    round=$1
    i=0
    while [ "$i" -lt 60 ]; do
        state=$(/usr/pkg/sbin/ot-ctl -I tun0 state 2>/dev/null | tr -d '\r' | sed -n '1p' || :)
        if [ "$state" = leader ]; then
            echo "CHECK-OTBR-LEADER round=${round}"
            return 0
        fi
        sleep 1
        i=$((i + 1))
    done
    echo "CHECK-OTBR-LEADER-TIMEOUT round=${round}"
    return 1
}

check_advertisements()
{
    round=$1
    routes=$(/usr/pkg/sbin/ot-ctl -I tun0 route 2>/dev/null || :)
    if ! printf '%s\n' "$routes" | awk -v prefix="$network_prefix" '$1 == prefix { found = 1 } END { exit !found }'; then
        echo "CHECK-OTBR-ROUTE-MISSING round=${round}"
        printf '%s\n' "$routes" | awk 'NF { print "CHECK-OTBR-ROUTE-TOKEN=" $1 }'
        return 1
    fi
    i=0
    while [ "$i" -lt 30 ]; do
        netdata=$(/usr/pkg/sbin/ot-ctl -I tun0 netdata show 2>/dev/null || :)
        if printf '%s\n' "$netdata" | awk -v prefix="$network_prefix" '$1 == prefix { found = 1 } END { exit !found }' &&
            printf '%s\n' "$netdata" | grep -Eq "^${service_id} "; then
            echo "CHECK-OTBR-ROUTE-AND-SERVICE round=${round}"
            return 0
        fi
        sleep 1
        i=$((i + 1))
    done
    echo "CHECK-OTBR-NETDATA-ROUTE-OR-SERVICE-MISSING round=${round}"
    return 1
}

start_agent initial
if ! ctl dataset init new || ! ctl dataset commit active || ! ctl ifconfig up || ! ctl thread start; then
    echo CHECK-OTBR-NETWORK-SETUP-FAILED
    exit 1
fi
wait_for_leader initial
if ! ctl_done route add "$network_prefix" s med ||
    ! ctl_done service add "$service_id" 112233 aabbcc ||
    ! ctl_done srp server enable || ! ctl_done netdata register; then
    echo CHECK-OTBR-ADVERTISEMENT-SETUP-FAILED
    exit 1
fi
check_advertisements initial
stop_agent

start_agent restart
if ! ctl thread start; then
    echo CHECK-OTBR-RESTART-START-FAILED
    exit 1
fi
wait_for_leader restart
if ! ctl_done route add "$network_prefix" s med ||
    ! ctl_done service add "$service_id" 112233 aabbcc ||
    ! ctl_done srp server enable || ! ctl_done netdata register; then
    echo CHECK-OTBR-RESTART-ADVERTISEMENT-SETUP-FAILED
    exit 1
fi
check_advertisements restart
stop_agent

echo CHECK-OTBR-NETWORK-RECOVERED
