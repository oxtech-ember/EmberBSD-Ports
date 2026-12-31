#!/bin/sh
# Exercise the AArch64 JACK package in an isolated guest with a fresh display.
set -eu
test "$(id -u)" != 0
: "${DISPLAY:?run under Xvfb}"
sf=${1:-$(dirname "$0")/ember-probe.sf2}
test -r "$sf"
work=$(mktemp -d "${TMPDIR:-/tmp}/jack-test.XXXXXXXX")
export HOME="$work" XDG_CONFIG_HOME="$work/config" XDG_DATA_HOME="$work/data"
mkdir -p "$XDG_CONFIG_HOME/rncbc.org"
printf '[Options]\nQueryClose=false\nSystemTrayQueryClose=false\n' > "$XDG_CONFIG_HOME/rncbc.org/Qsynth.conf"
jackd -r -d dummy -r 48000 -p 1024 >"$HOME/server" 2>&1 &
s=$!
cleanup() {
    rc=$?
    for pid in ${h:-} ${q:-} ${y:-}; do kill "$pid" 2>/dev/null || :; done
    sleep 1
    for pid in ${h:-} ${q:-} ${y:-}; do kill -KILL "$pid" 2>/dev/null || :; done
    for pid in ${h:-} ${q:-} ${y:-}; do wait "$pid" 2>/dev/null || :; done
    kill "$s" 2>/dev/null || :
    wait "$s" 2>/dev/null || :
    if [ "$rc" != 0 ]; then
        tail -n 12 "$HOME/server" "$HOME/hydrogen.txt" "$HOME/ctl.txt" "$HOME/qsynth.txt" 2>/dev/null || :
    fi
    rm -rf "$work"
}
trap cleanup EXIT
sleep 2
kill -0 "$s"
hydrogen --driver jack >"$HOME/hydrogen.txt" 2>&1 &
h=$!
qjackctl >"$HOME/ctl.txt" 2>&1 &
q=$!
test -x /usr/pkg/bin/qsynth
qsynth --no-midi-in --audio-driver jack --connect-jack-outputs "$sf" >"$HOME/qsynth.txt" 2>&1 &
y=$!
python3.15 - <<'PY'
import ctypes as c, errno, time
j=c.CDLL('/usr/pkg/lib/libjack.so.0', use_errno=True)
j.jack_ringbuffer_create.restype = c.c_void_p
ring = c.c_void_p(j.jack_ringbuffer_create(1024))
assert ring
assert j.jack_ringbuffer_mlock(ring) == -1 and c.get_errno() == errno.ENOTSUP
j.jack_ringbuffer_free(ring)
j.jack_client_open.restype=c.c_void_p
p=c.c_void_p(j.jack_client_open(b'EmberCheck',1,None))
assert p
j.jack_get_ports.restype=c.POINTER(c.c_char_p)
names=[]
for _ in range(45):
    time.sleep(1)
    ptr=j.jack_get_ports(p,None,None,0)
    assert ptr
    names=[]
    while ptr[len(names)]:
        names.append(ptr[len(names)].decode().lower())
    j.jack_free(c.cast(ptr,c.c_void_p))
    if {'hydrogen:out_l', 'hydrogen:out_r', 'qsynth:left', 'qsynth:right'}.issubset(names):
        break
else:raise SystemExit('Unavailable JACK client '+str(names))
print('JACK ports',names)
assert j.jack_client_close(p)==0
PY
kill -0 "$q" "$h" "$s" ${y:-}
echo AUDIO-PASS
