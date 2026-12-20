#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). scripts/cross-bulk.sh build runs several
# packages at once on a small graph with a recording bmake: independent
# packages overlap, a package starts only after its dependencies are
# installed, installs into one package database never overlap, a failure
# blocks its dependents transitively, a skipped dependency blocks too,
# packages share one jobserver FIFO with a token per CPU, a second run builds only the failure
# again while checking the done package archives, a new PKGNAME, a missing
# or a changed package file builds a done package again, SIGTERM lets the running
# packages finish but starts no new one, and
# a package gets one build run (package-install) after show-vars and clean,
# a leaf of the order (j) is only packaged, and a later order that needs it
# installs its verified archive, a leaf installed from an earlier build is
# replaced; a verified archive replaces another installed version of its
# package.
# Usage: cross-bulk-parallel.sh NEW_OUTPUT
set -eu
[ "$#" = 1 ] || { [ "$#" = 2 ] && { [ "$2" = --ninja-tail ] || [ "$2" = --ninja-replace ] || [ "$2" = --ninja-drain ]; }; } || {
    echo 'Usage: cross-bulk-parallel.sh NEW_OUTPUT [--ninja-tail|--ninja-replace|--ninja-drain]' >&2
    exit 2
}
out=$1
case "$out" in /*) ;; *) echo 'NEW_OUTPUT must be absolute' >&2; exit 2 ;; esac
case "$out" in *[!A-Za-z0-9_./-]*) echo 'Use simple paths.' >&2; exit 2 ;; esac
[ ! -e "$out" ] || exit 2
ports=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)
if grep -Eq 'nproc|sysctl -n hw\.ncpu|getconf _NPROCESSORS_ONLN' "$ports/scripts/cross-bulk.sh"; then
    echo 'FAIL: cross-bulk contains a local CPU detector' >&2
    exit 1
fi
mkdir -p "$out/tree/t" "$out/packages/All" "$out/active" "$out/work" "$out/target-db" "$out/bin"
# The pkg_add wrapper runs pkg_add as the SDK writer of its package database.
: "${CROSS_BULK_TEST_SDK_SOURCE:?Set CROSS_BULK_TEST_SDK_SOURCE to the selected SDK source}"
mkdir -p "$out/sdk/scripts"
ln -s "$CROSS_BULK_TEST_SDK_SOURCE/src" "$out/sdk/src"
ln -s "$CROSS_BULK_TEST_SDK_SOURCE/scripts/prefix-lock.py" "$out/sdk/scripts/prefix-lock.py"
host_python=${CROSS_BULK_TEST_HOST_PYTHON:?Select the SDK host Python}
real_shasum=$(command -v shasum)
# mksh can report its sleep builtin. Resolve sleep with the original PATH,
# before the tracing wrapper is installed, to avoid recursive exec.
CROSS_BULK_TEST_BASE_PATH=$PATH
export CROSS_BULK_TEST_BASE_PATH
real_sleep=$out/bin/base-sleep
cat > "$real_sleep" <<'WRAP'
#!/bin/sh
PATH=${CROSS_BULK_TEST_BASE_PATH:?}
export PATH
exec sleep "$@"
WRAP
chmod +x "$real_sleep"
cat > "$out/bin/shasum" <<WRAP
#!/bin/sh
echo "\$*" >> $out/shasum-calls
exec $real_shasum "\$@"
WRAP
cat > "$out/bin/selected-python" <<WRAP
#!/bin/sh
case "\$*" in
    *resolve-jobs.py*) echo "\$*" >> $out/selected-python-calls ;;
    *stage-local-configure-preserve.py*) exit 0 ;; # covered in the stage fixtures
    *) exec "$host_python" "\$@" ;;
esac
while [ "\$#" -gt 0 ]; do
    case "\$1" in --jobs) echo "\$2"; exit 0 ;; esac
    shift
done
echo "\${FAKE_CPU_COUNT:-10}"
WRAP
chmod +x "$out/bin/shasum" "$out/bin/selected-python"
cat > "$out/bin/sleep" <<WRAP
#!/bin/sh
if [ "\${TRACE_SLEEP:-}" = yes ]; then
    printf '%s\n' "\$1" >> $out/sleep-requests
    case "\$1" in *.*) printf '%s\n' "\$1" >> $out/sleep-fractions ;; esac
    if [ "\${WAIT_FOR_CAP:-}" = yes ] && [ "\$1" = 1 ]; then : > $out/cap-seen; fi
fi
exec "$real_sleep" "\$@"
WRAP
chmod +x "$out/bin/sleep"
: > "$out/errors"
: > "$out/edges"
# PACKAGE DEPENDENCIES...
while read -r pkg deps; do
    mkdir "$out/tree/t/$pkg"
    echo "t/$pkg t/$pkg" >> "$out/edges"
    for dep in $deps; do
        echo "t/$dep t/$pkg" >> "$out/edges"
        echo "$dep" >> "$out/tree/t/$pkg/deps"
    done
done <<'GRAPH'
a
b
c
f
h
d a b
e f
g e
i h
j d c
GRAPH
: > "$out/tree/t/f/fail"
echo 'not for this profile' > "$out/tree/t/h/skip"
# The pkg_add that pkgsrc would run: installs into one database never overlap.
cat > "$out/pkg_add" <<WRAP
#!/bin/sh
[ "\$1" = -K ] || { echo "pkg_add without -K: \$*" >> $out/errors; exit 1; }
db=\$(basename "\$2")
mkdir $out/adding-\$db 2> /dev/null || echo "OVERLAP \$db \$3" >> $out/errors
sleep 0.3
rmdir $out/adding-\$db
case "\$3" in
    */early-1.0.tgz)
        if [ ! -e "$out/early-wrapper" ]; then
            [ "\${CROSS_BULK_PKG_ADD_JOB:-}" = t_early ] && [ -f "$out/early-state/run/t_early.archive" ] &&
                { [ -f "$out/early-state/run/t_early.packaged.result" ] ||
                  grep -q '^t/early early-1.0 ' "$out/early-state/packaged"; } || {
                echo 'pkg_add ran before the target archive receipt' >> "$out/errors"
                exit 41
            }
            cp "$out/early-state/run/pkg_add" "$out/early-wrapper" || exit 1
        fi
        : > "\$2/early-1.0" ;;
    *) : > "\$2/\$3" ;;
esac
WRAP
mkdir -p "$out/registrations"
cat > "$out/pkg_info" <<WRAP
#!/bin/sh
ref=\${3:-\$2}
case "\${ref##*/}" in
    long|long-[0-9]*|short1|short1-[0-9]*)
        if [ -n "\${TAIL_PKG_INFO:-}" ]; then exec "\$TAIL_PKG_INFO" -K "\$TAIL_WORK/real-db" "\$@"; fi ;;
esac
case "\$1" in
    -e)
        [ -f "$out/registrations/\$2" ] && { echo "\$2"; exit 0; }
        # BASE_PKG_INFO=yes: a PKGBASE matches any installed version.
        [ "\${BASE_PKG_INFO:-}" = yes ] || exit 1
        for f in "$out/registrations/\$2"-[0-9]*; do [ -f "\$f" ] && { echo "\${f##*/}"; exit 0; }; done
        exit 1 ;;
    -q) case "\$3" in /*) cat "\$3" ;; *) cat "$out/registrations/\$3" ;; esac ;;
    *) exit 1 ;;
esac
WRAP
chmod +x "$out/pkg_info"
cat > "$out/bmake" <<WRAP
#!/bin/sh
out=$out
real_sleep=$real_sleep
echo "\$*" >> \$out/calls
dir= target= varname= varnames= add= jobs=
while [ "\$#" -gt 0 ]; do
    case "\$1" in
        -C) dir=\$2; shift 2 ;;
        VARNAME=*) varname=\${1#VARNAME=}; shift ;;
        VARNAMES=*) varnames=\${1#VARNAMES=}; shift ;;
        _DEPENDS_FILE=*) depends=\${1#*=}; shift ;;
        _RDEPENDS_FILE=*) rdepends=\${1#*=}; shift ;;
        NATIVE_PKG_ADD_CMD=*) add=\${1#NATIVE_PKG_ADD_CMD=}; shift ;;
        MAKE_JOBS=*) jobs=\${1#MAKE_JOBS=}; shift ;;
        *=*) shift ;;
        *) target=\$1; shift ;;
    esac
done
pkg=\${dir##*/}
work()
{
    [ ! -f \$out/work/\$pkg.built ] || return 0
    for dep in \$(cat \$dir/deps 2> /dev/null); do
        [ -f \$out/packages/All/\$dep-1.0.tgz ] || echo "ORDER \$pkg before \$dep" >> \$out/errors
    done
    mkdir \$out/active/\$pkg
    echo "start \$pkg \$jobs" >> \$out/budget-events
    ls \$out/active | wc -l >> \$out/concurrency
    if [ "\${WAIT_FOR_CAP:-}" = yes ] && [ "\$pkg" = one ]; then
        n=0
        while [ ! -f \$out/cap-seen ] && [ "\$n" -lt 200 ]; do
            "\$real_sleep" 0.05
            n=\$((n + 1))
        done
        [ -f \$out/cap-seen ] || { echo 'cap wait timed out' >> \$out/errors; exit 1; }
    elif [ -n "\${CROSS_BULK_TEST_NINJA_PROBE:-}" ]; then
        "\$CROSS_BULK_TEST_HOST_PYTHON" -B "\$CROSS_BULK_TEST_NINJA_PROBE" worker "\$pkg" "\$jobs" || exit 1
    else
        sleep \${FAKE_SLEEP:-2}
    fi
    ls \$out/active | wc -l >> \$out/concurrency
    echo "finish \$pkg \$jobs" >> \$out/budget-events
    rmdir \$out/active/\$pkg
    [ ! -f \$dir/fail ] || { echo "intentional package failure: \$pkg" >&2; exit 1; }
    : > \$out/work/\$pkg.built
}
stage_cookies()
{
    mkdir -p \$out/work/\$pkg
    echo "\$1" > \$out/work/\$pkg/.extract_done
    : > \$out/work/\$pkg/.depends
    : > \$out/work/\$pkg/.rdepends
}
case "\$target" in
    show-var)
        case "\$varname" in
            EMBERBSD_NATIVE_TOOLSET_VERIFIED) echo fake ;;
            EMBERBSD_HOST_PYTHON) echo $out/bin/selected-python ;;
            EMBERBSD_SDK_SOURCE) echo $out/sdk ;;
            PACKAGES) echo \$out/packages ;;
            PKG_INFO) echo \$out/pkg_info ;;
            HOST_PKG_INFO) echo \$out/pkg_info -K \$out/native-db ;;
            NATIVE_PKG_ADD_CMD) echo \$out/pkg_add ;;
            DISTDIR) echo \$out/distfiles ;;
            PKG_SKIP_REASON) cat "\$dir/skip" 2> /dev/null || echo ;;
            WRKOBJDIR) [ "\${NO_WRKOBJ:-no}" = yes ] || echo \$out/work ;;
            *) echo ;;
        esac ;;
    show-vars)
        if [ -f "\$dir/block-result" ]; then
            mkdir -p "\$(cat "\$dir/block-result")" || exit 1
            exit 1
        fi
        if [ -f \$dir/vars-fail ]; then echo 'intentional worker metadata failure' >&2; exit 1; fi
        if [ "\$varnames" = 'EMBERBSD_HOST_PYTHON EMBERBSD_SDK_SOURCE' ]; then
            echo \$out/bin/selected-python
            echo \$out/sdk
        else
            version=\$(cat \$dir/version 2> /dev/null || echo 1.0)
            for field in \$varnames; do
                case "\$field" in
                    PACKAGES) echo \$out/packages ;;
                    PKG_INFO) echo \$out/pkg_info ;;
                    HOST_PKG_INFO) echo \$out/pkg_info -K \$out/native-db ;;
                    NATIVE_PKG_ADD_CMD) echo \$out/pkg_add ;;
                    _PKG_DBDIR) echo \$out/target-db ;;
                    _HOST_PKG_DBDIR) echo \$out/native-db ;;
                    PKGNAME) echo "\$pkg-\$version" ;;
                    WRKDIR) echo "\$out/work/\$pkg" ;;
                    WRKOBJDIR) if [ "\${NO_WRKOBJ:-no}" = yes ]; then echo; else echo "\$out/work"; fi ;;
                    PKG_SKIP_REASON) cat \$dir/skip 2> /dev/null || echo ;;
                    PKGBASE) echo "\$pkg" ;;
                    PKGVERSION_NOREV) echo "\$version" ;;
                    PKGFILE) echo "\$out/packages/All/\$pkg-\$version.tgz" ;;
                    .CURDIR) echo "\$dir" ;;
                    .MAKE.MAKEFILES) echo "\$dir/Makefile" ;;
                    *) echo ;;
                esac
            done
        fi ;;
    clean) rm -rf \$out/work/\$pkg \$out/work/\$pkg.built ;;
    *.rdepends|*.depends) : > "\$depends"; : > "\$rdepends" ;;
    _package-clean|depends-clean) : ;;
    depends) ;;
    package)
        work
        name=\$pkg-\$(cat \$dir/version 2> /dev/null || echo 1.0)
        echo "@name \$name" > \$out/packages/All/\$name.tgz
        stage_cookies "\$name" ;;
    real-package-install)
        name=\$pkg-\$(cat \$dir/version 2> /dev/null || echo 1.0)
        \$add -K \$out/target-db \$pkg || exit 1
        cp \$out/packages/All/\$name.tgz \$out/registrations/\$name ;;
    replace-names) ;;
    replace-destdir)
        name=\$pkg-\$(cat \$dir/version 2> /dev/null || echo 1.0)
        rm -f \$out/registrations/\$pkg-[0-9]*
        cp \$out/packages/All/\$name.tgz \$out/registrations/\$name ;;
    replace)
        if [ -n "\${CROSS_BULK_TEST_NINJA_PROBE:-}" ]; then
            "\$CROSS_BULK_TEST_HOST_PYTHON" -B "\$CROSS_BULK_TEST_NINJA_PROBE" replace "\$pkg" "\$jobs"
        else
            name=\$pkg-\$(cat \$dir/version 2> /dev/null || echo 1.0)
            rm -f \$out/registrations/\$pkg-[0-9]*
            cp \$out/packages/All/\$name.tgz \$out/registrations/\$name
        fi ;;
    package-install)
        work
        name=\$pkg-\$(cat \$dir/version 2> /dev/null || echo 1.0)
        archive=\$out/packages/All/\$name.tgz
        if [ "\$pkg" = early ]; then
            echo "@name \$name" > \$archive
            \$add -K \$out/target-db \$archive || exit 1
        else
            \$add -K \$out/target-db \$pkg || exit 1
            echo "@name \$name" > \$archive
        fi
        cp \$archive \$out/registrations/\$name
        stage_cookies "\$name" ;;
    *) echo "UNKNOWN \$target" >> \$out/errors; exit 1 ;;
esac
WRAP
chmod +x "$out/bmake" "$out/pkg_add"
fail() { echo "FAIL: $*" >&2; exit 1; }
newstate()
{
    rm -rf "$out/state"
    mkdir "$out/state"
    cp "$out/edges" "$out/state/edges"
    tsort "$out/edges" > "$out/state/order"
}
# Instrument the selected shell even when it provides a sleep builtin.
# Keep the controller's normal $0 and positional arguments.
run_bulk()
{
    sh -c '
        sleep() { env sleep "$@"; }
        script=$1
        shift
        state=$3
        manifest=$state/test-stage-manifest
        root=${state%/*}
        # This shim bypasses the supervisor. Supply its worker tokens.
        host_fifo=$root/test-host.fifo
        rm -f "$host_fifo"
        mkfifo -m 600 "$host_fifo"
        exec 7<> "$host_fifo"
        capacity=${CROSS_BULK_CPUS:-${FAKE_CPU_COUNT:-10}}
        tokens=
        i=0
        while [ "$i" -lt "$capacity" ]; do tokens=${tokens}+; i=$((i + 1)); done
        printf "%s" "$tokens" >&7
        : > "$manifest"
        while IFS= read -r node; do
            echo "$root/work/${node##*/}" >> "$manifest"
        done < "$2"
        CROSS_BULK_STAGE_MANIFEST=$manifest
        CROSS_BULK_HOST_FIFO=$host_fifo
        CROSS_BULK_SUPERVISED="$PPID|$1|$2|$3"
        export CROSS_BULK_STAGE_MANIFEST CROSS_BULK_HOST_FIFO CROSS_BULK_SUPERVISED
        . "$script"
    ' "$ports/scripts/cross-bulk.sh" "$ports/scripts/cross-bulk.sh" "$@"
}
bulk()
{
    PATH=$out/bin:$PATH BMAKE=$out/bmake MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree CROSS_BULK_CPUS=6 CROSS_BULK_JOBS=3 \
        run_bulk build "$out/state/order" "$out/state" > "$out/bulk.log" 2>&1
}
bulk_selected()
{
    PATH=$out/bin:$PATH BMAKE=$out/bmake MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree CROSS_BULK_CPUS=6 CROSS_BULK_JOBS=3 \
        run_bulk selected-build "$out/state/order" "$out/state" > "$out/selected-build.log" 2>&1
}
bulk_trace()
{
    TRACE_SLEEP=yes PATH=$out/bin:$PATH BMAKE=$out/bmake MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree \
        CROSS_BULK_CPUS=6 CROSS_BULK_JOBS=3 \
        run_bulk build "$out/state/order" "$out/state" > "$out/bulk.log" 2>&1
}
bulk_expected_failure()
{
    rc=0
    bulk || rc=$?
    [ "$rc" = 1 ] || fail "build with failed/blocked packages exited $rc, expected 1: $(cat "$out/bulk.log")"
}
bulk_auto_cpus()
{
    PATH=$out/bin:$PATH BMAKE=$out/bmake MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree CROSS_BULK_CPUS= CROSS_BULK_JOBS=3 \
        run_bulk build "$out/state/order" "$out/state" > "$out/bulk.log" 2>&1
}
budget_bulk()
{
    budget_cpu=$1 budget_workers=$2 budget_resolved=$3 budget_state=$4
    PATH=$out/bin:$PATH BMAKE=$out/bmake MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree \
        CROSS_BULK_CPUS="$budget_cpu" CROSS_BULK_JOBS="$budget_workers" \
        FAKE_CPU_COUNT="$budget_resolved" FAKE_SLEEP=0.4 \
        run_bulk build "$budget_state/order" "$budget_state" > "$out/budget.log" 2>&1
}
new_budget_state()
{
    budget_count=${1:-6}
    mkdir -p "$out/tree/budget"
    : > "$out/budget-edges"
    budget_index=1
    while [ "$budget_index" -le "$budget_count" ]; do
        budget_pkg=p$budget_index
        # Each budget case measures compilation from its own fresh fixture.
        rm -rf "$out/work/$budget_pkg" "$out/work/$budget_pkg.built" "$out/packages/All/$budget_pkg-1.0.tgz"
        mkdir -p "$out/tree/budget/$budget_pkg"
        echo "budget/$budget_pkg budget/$budget_pkg" >> "$out/budget-edges"
        budget_index=$((budget_index + 1))
    done
    rm -rf "$out/budget-state"
    mkdir "$out/budget-state"
    cp "$out/budget-edges" "$out/budget-state/edges"
    tsort "$out/budget-edges" > "$out/budget-state/order"
}
# Every package gets MAKE_JOBS, the CPU count divided by the worker count.
run_budget_case()
{
    budget_cpu=$1 budget_workers=$2 budget_resolved=$3
    budget_expected_workers=$4 budget_expected_share=$5 budget_count=${6:-6}
    new_budget_state "$budget_count"
    : > "$out/budget-events"
    : > "$out/concurrency"
    : > "$out/selected-python-calls"
    budget_bulk "$budget_cpu" "$budget_workers" "$budget_resolved" "$out/budget-state" ||
        fail "budget case failed: cpu=$budget_cpu workers=$budget_workers: $(cat "$out/budget.log")"
    [ "$(grep -c '^start ' "$out/budget-events")" = "$budget_count" ] || fail 'budget graph did not run all packages'
    [ "$(grep -c '^finish ' "$out/budget-events")" = "$budget_count" ] || fail 'budget graph did not finish all packages'
    budget_shares=$(awk '$1 == "start" { print $3 }' "$out/budget-events" | sort -u | tr '\n' ' ')
    [ "$budget_shares" = "$budget_expected_share " ] ||
        fail "package shares were '$budget_shares', expected '$budget_expected_share '"
    grep -q "Building with $budget_expected_workers packages at once" "$out/budget.log" ||
        fail "wrong worker count: $(cat "$out/budget.log")"
}
reject_budget_case()
{
    budget_cpu=$1 budget_workers=$2 budget_resolved=$3 budget_message=$4
    new_budget_state
    : > "$out/calls"
    rc=0
    budget_bulk "$budget_cpu" "$budget_workers" "$budget_resolved" "$out/budget-state" || rc=$?
    [ "$rc" = 2 ] || fail "invalid CPU budget exited $rc, expected validation failure: $(cat "$out/budget.log")"
    grep -q "$budget_message" "$out/budget.log" || fail "unclear CPU budget refusal: $(cat "$out/budget.log")"
    ! grep -Eq '(^|[[:space:]])(clean|depends|package|package-install)([[:space:]]|$)' "$out/calls" ||
        fail 'invalid CPU budget started package work'
    [ ! -e "$out/budget-state/run" ] && [ ! -e "$out/budget-state/build.lock" ] ||
        fail 'invalid CPU budget created scheduler state'
}
# Count actual package-work invocations independently of read-only input queries.
calls() { awk -v pkg="$1" 'index($0,"/tree/t/" pkg " ") && $NF ~ /^(clean|package-install|package|replace)$/ {n++} END {print n+0}' "$out/calls"; }

if [ "$#" = 2 ]; then
    : "${CROSS_BULK_TEST_HOST_PYTHON:?}" "${CROSS_BULK_TEST_SDK_SOURCE:?}"
    [ "$2" = --ninja-drain ] || : "${CROSS_BULK_TEST_NINJA_PROBE:?}"
    : > "$out/edges"
    case "$2" in
        --ninja-tail) packages='long short1 short2 short3 short4'; capacity=10 jobs=5 ;;
        --ninja-replace)
            packages='long short1 next1 next2'; capacity=4 jobs=2
            for next in next1 next2; do
                for prev in long short1; do echo "t/$prev t/$next" >> "$out/edges"; done
            done ;;
        --ninja-drain)
            packages='long peer short late'; capacity=6 jobs=3
            echo 't/long t/late' >> "$out/edges"
            echo 't/peer t/late' >> "$out/edges"
            echo 't/short t/late' >> "$out/edges" ;;
    esac
    for pkg in $packages; do
        mkdir -p "$out/tree/t/$pkg"
        echo "t/$pkg t/$pkg" >> "$out/edges"
    done
    newstate
    if [ "$2" = --ninja-drain ]; then
        drain_probe=$out/ninja-drain-probe.py
        cat > "$drain_probe" <<'PY'
import os
from pathlib import Path
import sys
import time

root = Path(os.environ['CROSS_BULK_TEST_OUT'])
mode, package, jobs = sys.argv[1:]
if mode != 'worker':
    raise SystemExit('unknown fixture action')
while not (root / 'release/all').exists() and not (root / 'release' / package).exists():
    time.sleep(0.025)
PY
        chmod +x "$drain_probe"
        mkdir -p "$out/release"
        : > "$out/budget-events"
        CROSS_BULK_TEST_OUT=$out \
        CROSS_BULK_TEST_NINJA_PROBE=$drain_probe \
        PATH=$out/bin:$PATH BMAKE=$out/bmake MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree \
            CROSS_BULK_CPUS=$capacity CROSS_BULK_JOBS=$jobs \
            sh "$ports/scripts/cross-bulk.sh" build "$out/state/order" "$out/state" > "$out/drain.log" 2>&1 &
        drain_pid=$!
        drain_cleanup()
        {
            : > "$out/release/all"
            if [ -n "${drain_pid:-}" ]; then
                kill -TERM "$drain_pid" 2> /dev/null || :
                wait "$drain_pid" 2> /dev/null || :
            fi
        }
        trap 'drain_cleanup' EXIT HUP INT TERM
        n=0
        while [ "$(grep -c '^start ' "$out/budget-events")" -lt 3 ] || [ ! -p "$out/state/run/jobserver" ]; do
            n=$((n + 1)); [ "$n" -lt 400 ] || fail "live Ninja workers did not start: $(cat "$out/drain.log")"
            sleep 0.05
        done
        [ "$(cat "$out/state/build.lock/pid")" = "$drain_pid" ] || fail 'drain signal target is not the scheduler PID'
        [ "$(grep -c '^start ' "$out/budget-events")" = 3 ] || fail 'queued package started before the drain signal'
        # The probe takes no tokens: the shared FIFO holds one per CPU.
        tokens=$("$CROSS_BULK_TEST_HOST_PYTHON" -B -c 'import os, sys
fd = os.open(sys.argv[1], os.O_RDWR | os.O_NONBLOCK)
data = os.read(fd, 4096)
os.write(fd, data)
print(len(data), set(data.decode()))' "$out/state/run/jobserver")
        [ "$tokens" = "$capacity {'+'}" ] || fail "shared jobserver held '$tokens', expected $capacity tokens"
        for budget_key in t_long t_peer t_short; do
            [ ! -e "$out/state/run/$budget_key.jobs" ] || fail 'a worker kept a private CPU allocation'
        done
        kill -TERM "$drain_pid"
        n=0
        while [ ! -f "$out/state/build.lock/stop" ]; do
            n=$((n + 1)); [ "$n" -lt 100 ] || fail 'scheduler did not acknowledge TERM'
            sleep 0.05
        done
        : > "$out/release/short"
        n=0
        while [ "$(grep -c '^finish short ' "$out/budget-events")" != 1 ]; do
            [ "$(grep -c '^start ' "$out/budget-events")" = 3 ] || fail 'queued package started after TERM'
            n=$((n + 1)); [ "$n" -lt 200 ] || fail 'short worker has not completed'
            sleep 0.05
        done
        sleep 0.5
        [ "$(grep -c '^start ' "$out/budget-events")" = 3 ] || fail 'queued package started while draining'
        : > "$out/release/long"
        : > "$out/release/peer"
        rc=0
        wait "$drain_pid" || rc=$?
        drain_pid=
        [ "$rc" = 143 ] || fail "drained Ninja build exited $rc, expected 143"
        [ "$(grep -c '^start ' "$out/budget-events")" = 3 ] || fail 'queued package started after TERM'
        [ ! -e "$out/state/build.lock" ] || fail 'drained Ninja build left its lock'
        trap - EXIT HUP INT TERM
        echo 'PASS: running workers drained after TERM on the shared jobserver, no new package dispatch'
        exit 0
    fi
    # The normal scheduler, package-install barrier and selected CPU resolver.
    # The replacement case uses real pkg_add on its isolated database.
    BMAKE=$ports/scripts/tests/lib/bmake-proxy.sh CROSS_BULK_TEST_REAL_BMAKE=$out/bmake \
        MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree CROSS_BULK_CPUS=$capacity CROSS_BULK_JOBS=$jobs \
        run_bulk build "$out/state/order" "$out/state" > "$out/bulk.log" 2>&1 || {
            cat "$out/bulk.log" >&2
            tail -n 12 "$out"/state/logs/*.worker.log >&2
            exit 1
        }
    exit 0
fi

# Recheck a skipped package from a stale order without using the host pkgsrc
# tree. The recording bmake rejects a fetch target and logs every call.
mkdir "$out/stale-fetch" "$out/distfiles"
echo t/h > "$out/stale-fetch/order"
: > "$out/stale-fetch/edges"
BMAKE=$out/bmake MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree \
    sh "$ports/scripts/cross-bulk.sh" fetch "$out/stale-fetch/order" "$out/stale-fetch"
[ ! -s "$out/stale-fetch/failed-fetch" ] || fail 'fetch tried a skipped package'
grep -Fxq 't/h not for this profile' "$out/stale-fetch/skipped" || fail 'fetch did not record the skipped package'

newstate
: > "$out/calls"
: > "$out/selected-python-calls"
cat > "$out/bin/ccache" <<WRAP
#!/bin/sh
[ "\$1" = --print-stats ] || exit 1
echo stats >> "$out/stats"
echo 'cache_miss 1'
WRAP
chmod +x "$out/bin/ccache"
bulk_expected_failure
[ "$(wc -l < "$out/stats")" -eq 2 ] || fail 'concurrent workers took duplicate ccache snapshots'
[ ! -s "$out/errors" ] || fail "$(cat "$out/errors")"
grep -Fxq "intentional package failure: f" "$out/state/logs/t_f.log" ||
    fail 'failed package stderr was not preserved in its package log'
grep -Fq "Package worker log: $out/state/logs/t_f.worker.log" "$out/bulk.log" ||
    fail 'failed package output did not identify its worker log'
grep -q 'selected SDK CPU capacity=6' "$out/bulk.log" || fail 'explicit CROSS_BULK_CPUS was not preserved'
[ "$(cat "$out/selected-python-calls")" = "-B -E -S $out/sdk/scripts/resolve-jobs.py --jobs 6" ] || fail 'explicit CROSS_BULK_CPUS did not use the shared resolver'
max=$(sort -n "$out/concurrency" | tail -n 1)
[ "$(calls a)" = 1 ] || fail "package a ran bmake $(calls a) times, expected package-install only"
[ "$max" -ge 2 ] || fail "at most $max package built at a time"
[ "$max" -le 3 ] || fail "$max packages at once, more than CROSS_BULK_JOBS=3"
grep -q 'MAKE_JOBS=2 ' "$out/calls" || fail 'MAKE_JOBS did not share the 6 CPU budget over 3 workers'
budget_peak=$(awk '$1 == "start" { used += $3; if (used > peak) peak = used }
    $1 == "finish" { used -= $3 } END { print peak + 0 }' "$out/budget-events")
[ "$budget_peak" -le 6 ] || fail "active MAKE_JOBS shares reached $budget_peak, over 6"
# j is a leaf: no package of the order needs it. It is only packaged.
[ "$(ls "$out/target-db" | tr '\n' ' ')" = 'a b c d ' ] || fail "installed: $(ls "$out/target-db")"
[ -f "$out/packages/All/j-1.0.tgz" ] || fail 'leaf j was not packaged'
[ "$(awk 'index($0,"/tree/t/j ") && $NF ~ /^package(-install)?$/ { print $NF }' "$out/calls")" = package ] ||
    fail 'leaf j did not run package alone'
[ "$(ls "$out/packages/reuse-keys" | wc -l | tr -d ' ')" = 5 ] || fail "reuse keys: $(ls "$out/packages/reuse-keys")"
[ "$(cut -d ' ' -f 1 "$out/state/done" | sort | tr '\n' ' ')" = 't/a t/b t/c t/d t/j ' ] ||
    fail "done: $(cat "$out/state/done")"
[ "$(cat "$out/state/failed")" = 't/f build' ] || fail "failed: $(cat "$out/state/failed")"
[ "$(sort "$out/state/blocked" | tr '\n' ' ')" = 't/e t/f t/g t/e t/i t/h ' ] ||
    fail "blocked: $(cat "$out/state/blocked")"
grep -q '^t/h not for this profile$' "$out/state/skipped" || fail 'h is not skipped'
[ "$(calls h)" = 0 ] || fail 'build invoked a package target for skipped h'
[ ! -e "$out/state/run" ] && [ ! -e "$out/state/build.lock" ] && [ ! -e "$out/state/locks" ] ||
    fail 'scheduler files left behind'

# A second run parses each done package once and builds the failure again.
: > "$out/calls"
: > "$out/shasum-calls"
: > "$out/stats"
bulk_expected_failure
[ "$(wc -l < "$out/stats")" -eq 2 ] || fail 'a mixed build did not collect one ccache delta'
for pkg in a b c d j; do
    [ "$(calls $pkg)" = 0 ] || fail "done package $pkg ran bmake $(calls $pkg) times"
done
[ "$(calls f)" = 2 ] || fail "failed package f ran $(calls f) build targets, expected the clean of its pre-extract metadata and one retry"
[ "$(calls e)" = 0 ] || fail 'blocked package e ran bmake'
for pkg in a b c d j; do
    [ -s "$out/packages/archive-digests/$pkg-1.0.tgz" ] || fail "missing digest record: $pkg"
    ! grep -Fq "$out/packages/All/$pkg-1.0.tgz" "$out/shasum-calls" || fail "rehashed archive: $pkg"
done

# Without an explicit override, use the selected SDK jobs resolver.
: > "$out/selected-python-calls"
rc=0
bulk_auto_cpus || rc=$?
[ "$rc" = 1 ] || fail "automatic CPU build exited $rc, expected 1: $(cat "$out/bulk.log")"
[ "$(cat "$out/selected-python-calls")" = "-B -E -S $out/sdk/scripts/resolve-jobs.py" ] || fail 'automatic CPU detection did not use the selected SDK resolver'
grep -q 'selected SDK CPU capacity=10' "$out/bulk.log" || fail "SDK resolver result was not used: $(cat "$out/bulk.log")"

# A done package whose PKGNAME changed, or whose package file is gone,
# builds again; an archive whose bytes differ from its reuse key record is
# never trusted: it is built again too.
echo 1.1 > "$out/tree/t/a/version"
rm "$out/packages/All/c-1.0.tgz"
echo changed > "$out/packages/All/b-1.0.tgz"
: > "$out/calls"
bulk_expected_failure
[ "$(calls a)" = 1 ] || fail "package a with a new PKGNAME ran bmake $(calls a) times, expected 1: its old WRKDIR was retired"
[ "$(calls c)" = 1 ] || fail "package c without its file ran bmake $(calls c) times, expected 1"
[ "$(calls b)" = 1 ] || fail "package b with a changed file ran bmake $(calls b) times, expected 1"
grep -q '^t/a a-1.1 ' "$out/state/done" || fail "no record of a-1.1: $(cat "$out/state/done")"
[ "$(cat "$out/packages/All/b-1.0.tgz")" = '@name b-1.0' ] || fail 'changed archive was trusted'
rm "$out/tree/t/a/version"

# Its verified a-1.0 archive replaces the other installed version a-1.1
# (pkg_add -U) without a build.
rm "$out/registrations/a-1.0"
: > "$out/calls"
BASE_PKG_INFO=yes bulk_expected_failure
[ "$(calls a)" = 0 ] || fail "a-1.0 with a verified archive was built again over a-1.1: $(calls a) bmake runs"
grep -q "/t/a .*replace-destdir" "$out/calls" || fail 'a-1.0 did not replace a-1.1 from its archive'
[ -f "$out/registrations/a-1.0" ] && [ ! -e "$out/registrations/a-1.1" ] ||
    fail "installed a: $(ls "$out/registrations")"

# A skipped prerequisite blocks its dependent even without a failed package.
rm "$out/tree/t/f/fail"
newstate
: > "$out/calls"
bulk_expected_failure
[ ! -s "$out/state/failed" ] || fail "blocked-only pass recorded a failure: $(cat "$out/state/failed")"
# A new state reuses every archive by its reuse key.
for pkg in a b c d j; do
    [ "$(calls $pkg)" = 0 ] || fail "new state rebuilt $pkg: $(calls $pkg) bmake runs"
done
[ "$(cat "$out/state/blocked")" = 't/i t/h' ] || fail "blocked-only state: $(cat "$out/state/blocked")"

# A later order that needs the leaf j installs its verified archive and
# builds nothing for it; the new leaf k is only packaged.
mkdir "$out/tree/t/k"
echo j > "$out/tree/t/k/deps"
cp "$out/edges" "$out/edges.saved"
printf '%s\n' 't/k t/k' 't/j t/k' >> "$out/edges"
newstate
: > "$out/calls"
bulk_expected_failure
[ "$(calls j)" = 0 ] || fail "the needed leaf j was built again: $(calls j) bmake runs"
grep -q "/t/j .*real-package-install" "$out/calls" || fail 'the needed leaf j was not installed from its archive'
[ -f "$out/target-db/j" ] || fail 'the needed leaf j is not installed'
[ -f "$out/packages/All/k-1.0.tgz" ] && [ ! -e "$out/target-db/k" ] || fail 'the new leaf k was not only packaged'
mv "$out/edges.saved" "$out/edges"
rm -r "$out/tree/t/k"

# A build packages an installed leaf without replacing its registration.
# selected-build with the saved graph then installs the current archive.
printf '@name j-1.0\n@comment an earlier build\n' > "$out/registrations/j-1.0"
cp "$out/registrations/j-1.0" "$out/earlier-j-registration"
rm "$out/packages/All/j-1.0.tgz"
newstate
: > "$out/calls"
BASE_PKG_INFO=yes bulk_expected_failure
[ ! -s "$out/state/failed" ] || fail "build failed the installed leaf: $(cat "$out/state/failed")"
grep -q '^t/j j-1.0 ' "$out/state/done" || fail "the installed leaf j was not built: $(cat "$out/state/failed")"
! grep -q "/t/j .*replace" "$out/calls" || fail 'build replaced the installed leaf'
cmp -s "$out/registrations/j-1.0" "$out/earlier-j-registration" || fail 'build changed the installed leaf registration'
! cmp -s "$out/registrations/j-1.0" "$out/packages/All/j-1.0.tgz" || fail 'build did not leave the old registration beside the new archive'
: > "$out/calls"
rc=0
BASE_PKG_INFO=yes bulk_selected || rc=$?
[ "$rc" = 1 ] || fail "selected-build with skipped h exited $rc: $(cat "$out/selected-build.log")"
grep -q "/t/j .*replace" "$out/calls" || fail 'selected-build did not replace the installed leaf from its current archive'
cmp -s "$out/registrations/j-1.0" "$out/packages/All/j-1.0.tgz" || fail 'selected-build left the old leaf registration installed'

# Once the skipped prerequisite is restored, all work completes successfully.
rm "$out/tree/t/h/skip"
newstate
bulk || fail "all-success build: $(cat "$out/bulk.log")"
[ ! -s "$out/state/failed" ] || fail "all-success pass recorded failures: $(cat "$out/state/failed")"
[ ! -s "$out/state/blocked" ] || fail "all-success pass recorded blocked nodes: $(cat "$out/state/blocked")"
[ "$(cut -d ' ' -f 1 "$out/state/done" | sort | tr '\n' ' ')" = 't/a t/b t/c t/d t/e t/f t/g t/h t/i t/j ' ] ||
    fail "all-success done: $(cat "$out/state/done")"

# Completed-node validation should not pay the old fixed one-second scheduler delay.
: > "$out/sleep-requests"
: > "$out/sleep-fractions"
bulk_trace || fail "completed-node pass: $(cat "$out/bulk.log")"
awk '{ if ($1 <= 0.1) short = 1; if ($1 > 1) long = 1 }
     END { if (NR == 0 || !short || long) exit 1 }' "$out/sleep-fractions" ||
    fail "completed-node pass had no prompt bounded waits: $(cat "$out/sleep-requests" | tr '\n' ' ')"

# An installer can request a replacement. Keep polling up to the one-second cap.
mkdir -p "$out/tree/long/one" "$out/long-state"
echo 'long/one long/one' > "$out/long-edges"
cp "$out/long-edges" "$out/long-state/edges"
tsort "$out/long-edges" > "$out/long-state/order"
: > "$out/long-state/done"
: > "$out/long-state/failed"
: > "$out/long-state/blocked"
: > "$out/long-state/skipped"
: > "$out/sleep-requests"
# The trash deleter sleeps too; without a WRKOBJDIR trace only the scheduler's waits.
NO_WRKOBJ=yes TRACE_SLEEP=yes WAIT_FOR_CAP=yes PATH=$out/bin:$PATH BMAKE=$out/bmake MAKECONF=$out/mk.conf \
    PKGSRCDIR=$out/tree CROSS_BULK_CPUS=6 CROSS_BULK_JOBS=1 \
    run_bulk selected-build "$out/long-state/order" "$out/long-state" > "$out/long.log" 2>&1 ||
    fail "long-worker wait pass: $(cat "$out/long.log")"
grep -Fxq 1 "$out/sleep-requests" ||
    fail "long-worker backoff did not reach its one-second cap: $(cat "$out/sleep-requests" | tr '\n' ' ')"
awk '$1 > 1 { bad = 1 }
     END { if (bad) exit 1 }' "$out/sleep-requests" ||
    fail "long-worker wait did not reach one-second cap: $(cat "$out/sleep-requests" | tr '\n' ' ')"

# A single archive worker needs no polling or replacement gate.
: > "$out/sleep-requests"
NO_WRKOBJ=yes TRACE_SLEEP=yes PATH=$out/bin:$PATH BMAKE=$out/bmake MAKECONF=$out/mk.conf \
    PKGSRCDIR=$out/tree CROSS_BULK_CPUS=6 CROSS_BULK_JOBS=1 \
    run_bulk build "$out/long-state/order" "$out/long-state" > "$out/archive.log" 2>&1 ||
    fail "single archive pass: $(cat "$out/archive.log")"
[ ! -s "$out/sleep-requests" ] || fail 'polled the only archive worker'

# Default workers use the selected SDK CPU count.
run_budget_case 1 '' 1 1 1
run_budget_case '' '' 5 5 1
[ "$(cat "$out/selected-python-calls")" = "-B -E -S $out/sdk/scripts/resolve-jobs.py" ] ||
    fail 'odd default capacity did not use selected SDK resolver'
run_budget_case 6 3 10 3 2
run_budget_case 6 2 10 2 3
run_budget_case 10 5 10 5 2 1
reject_budget_case 6 7 10 'CROSS_BULK_JOBS=7 exceeds resolved CPU capacity=6'

# SIGTERM: the running packages finish, nothing new starts.
for pkg in a b c d e f g h i j; do rm -rf "$out/work/$pkg" "$out/work/$pkg.built"; done
rm -r "$out/packages/reuse-keys"
newstate
: > "$out/calls"
FAKE_SLEEP=3 BMAKE=$out/bmake MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree CROSS_BULK_CPUS=6 CROSS_BULK_JOBS=3 \
    sh "$ports/scripts/cross-bulk.sh" build "$out/state/order" "$out/state" > "$out/bulk.log" 2>&1 &
pid=$!
n=0
until grep -q ' start ' "$out/state/progress" 2> /dev/null; do
    n=$((n + 1)); [ "$n" -lt 100 ] || fail 'no package started'
    sleep 0.1
done
[ "$(cat "$out/state/build.lock/pid")" = "$pid" ] || fail 'SIGTERM target is not the scheduler PID'
kill -TERM "$pid"
rc=0
wait "$pid" || rc=$?
[ "$rc" = 143 ] || fail "stopped build exited $rc, expected 143"
started=$(grep -c ' start ' "$out/state/progress")
finished=$(grep -c ' done \| FAILED ' "$out/state/progress")
[ "$started" = "$finished" ] || fail "$started started, $finished finished after SIGTERM"
[ "$(calls d)" = 0 ] && [ "$(calls j)" = 0 ] || fail 'a package started after SIGTERM'
[ ! -e "$out/state/build.lock" ] || fail 'stopped build left its state lock'

# A worker-side show-vars failure happens before the package log is opened.
# Keep its stderr in the worker log and identify that log in the result.
mkdir -p "$out/tree/t/worker-fail" "$out/worker-state"
: > "$out/tree/t/worker-fail/vars-fail"
echo 't/worker-fail t/worker-fail' > "$out/worker-edges"
cp "$out/worker-edges" "$out/worker-state/edges"
tsort "$out/worker-edges" > "$out/worker-state/order"
: > "$out/worker-state/done"
: > "$out/worker-state/failed"
: > "$out/worker-state/blocked"
: > "$out/worker-state/skipped"
rc=0
PATH=$out/bin:$PATH BMAKE=$out/bmake MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree \
    CROSS_BULK_CPUS=6 CROSS_BULK_JOBS=1 \
    run_bulk build "$out/worker-state/order" "$out/worker-state" > "$out/worker.log" 2>&1 || rc=$?
[ "$rc" = 1 ] || fail "worker-side failure exited $rc, expected 1: $(cat "$out/worker.log")"
grep -Fxq 'intentional worker metadata failure' "$out/worker-state/logs/t_worker-fail.worker.log" ||
    fail 'worker-side stderr was not preserved before the package log opened'
grep -Fq "Package worker log: $out/worker-state/logs/t_worker-fail.worker.log" "$out/worker.log" ||
    fail 'worker-side failure did not identify its log'

# A worker cannot create its temporary result on a full filesystem.
# A directory at that path produces a write failure without filling the disk.
mkdir -p "$out/tree/t/no-result" "$out/lost-state"
echo "$out/lost-state/run/t_no-result.tmp" > "$out/tree/t/no-result/block-result"
echo 't/no-result t/no-result' > "$out/lost-state/edges"
echo 't/no-result' > "$out/lost-state/order"
for record in done failed blocked skipped; do : > "$out/lost-state/$record"; done
rc=0
PATH=$out/bin:$PATH BMAKE=$out/bmake MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree \
    CROSS_BULK_CPUS=6 CROSS_BULK_JOBS=1 \
    run_bulk build "$out/lost-state/order" "$out/lost-state" > "$out/lost.log" 2>&1 || rc=$?
[ "$rc" = 1 ] || fail "worker without a result exited $rc"
grep -Fq 't_no-result exited without a result' "$out/lost.log" ||
    fail 'the scheduler did not report the missing result'
[ ! -s "$out/lost-state/done" ] && [ ! -s "$out/lost-state/failed" ] ||
    fail 'a missing worker result changed package receipts'
[ ! -e "$out/lost-state/build.lock" ] || fail 'lost worker left the build locked'

# A fresh target package must create its packaged receipt before pkg_add
# changes target-db. This uses the generated STATE/run/pkg_add wrapper and
# the archive passed by pkgsrc, rather than duplicating wrapper logic.
# early-user needs early, so early is installed, not only packaged.
mkdir -p "$out/tree/t/early" "$out/tree/t/early-user" "$out/early-state"
printf '%s\n' 't/early t/early' 't/early-user t/early-user' 't/early t/early-user' > "$out/early-edges"
cp "$out/early-edges" "$out/early-state/edges"
tsort "$out/early-edges" > "$out/early-state/order"
: > "$out/early-state/done"
: > "$out/early-state/failed"
: > "$out/early-state/blocked"
: > "$out/early-state/skipped"
rc=0
PATH=$out/bin:$PATH BMAKE=$out/bmake MAKECONF=$out/mk.conf PKGSRCDIR=$out/tree \
    CROSS_BULK_CPUS=6 CROSS_BULK_JOBS=1 \
    run_bulk build "$out/early-state/order" "$out/early-state" > "$out/early.log" 2>&1 || rc=$?
[ "$rc" = 0 ] || fail "fresh receipt package failed: $(cat "$out/early.log")"
grep -q '^t/early early-1.0 ' "$out/early-state/packaged" ||
    fail 'fresh package did not record its early packaged receipt'
grep -Fq 't/early early-1.0 ' "$out/early-state/done" ||
    fail 'fresh package did not complete after receipt'
[ -f "$out/target-db/early-1.0" ] || fail 'fresh package did not register target-db'
fresh_archive=$out/packages/All/early-1.0.tgz
fresh_sha=$(shasum -a 256 "$fresh_archive" | cut -d ' ' -f 1)
grep -Fxq "t/early early-1.0 $fresh_sha" "$out/early-state/done" ||
    fail 'fresh package receipt SHA differs from archive'

# The generated wrapper accepts an identical archive by cmp, but never
# records a same-basename archive for a different target package database.
mkdir -p "$out/receipt-cases/foreign-db" "$out/receipt-cases/copy" \
    "$out/receipt-cases/hardlink" "$out/receipt-cases/bad" "$out/no-shasum"
cp "$fresh_archive" "$out/receipt-cases/copy/early-1.0.tgz"
ln "$fresh_archive" "$out/receipt-cases/hardlink/early-1.0.tgz"
printf '%s\n' wrong-bytes > "$out/receipt-cases/bad/early-1.0.tgz"
receipt_wrapper=$out/early-wrapper
run_receipt_case()
{
    CROSS_BULK_PKG_ADD_JOB=$1 \
    CROSS_BULK_RECEIPT_ROOT=t/early \
    CROSS_BULK_RECEIPT_NAME=early-1.0 \
    CROSS_BULK_RECEIPT_ARCHIVE=$fresh_archive \
        "$receipt_wrapper" -K "$2" "$3"
}
run_receipt_case copy "$out/target-db" "$out/receipt-cases/copy/early-1.0.tgz"
run_receipt_case hardlink "$out/target-db" "$out/receipt-cases/hardlink/early-1.0.tgz"
[ -f "$out/copy.packaged.result" ] || fail 'cmp-equivalent archive did not get a receipt'
[ -f "$out/hardlink.packaged.result" ] || fail 'hardlink archive did not get a receipt'
run_receipt_case foreign "$out/receipt-cases/foreign-db" "$out/receipt-cases/copy/early-1.0.tgz"
[ -f "$out/receipt-cases/foreign-db/early-1.0" ] || fail 'foreign pkgdb did not receive its package'
[ ! -e "$out/foreign.packaged.result" ] || fail 'foreign pkgdb created a target receipt'
run_receipt_case bad "$out/target-db" "$out/receipt-cases/bad/early-1.0.tgz"
[ ! -e "$out/bad.packaged.result" ] || fail 'same-basename changed archive was trusted'

# A fresh helper call works without an external shasum command, proving the
# selected SDK Python hashlib path. A later mutation of the cached archive
# is rejected by its recorded identity and SHA.
PATH="$out/no-shasum" "$host_python" -B -E -S \
    "$ports/scripts/cross-bulk-package-receipt.py" "$out/fresh-hash" \
    t/early early-1.0 "$fresh_archive" > "$out/fresh-hash.out"
grep -Eq '^[0-9a-f]{64}$' "$out/fresh-hash.out" || fail 'hashlib receipt was not a SHA256'
printf '%s\n' mutated > "$fresh_archive"
if PATH="$out/no-shasum" "$host_python" -B -E -S \
    "$ports/scripts/cross-bulk-package-receipt.py" "$out/fresh-hash" \
    t/early early-1.0 "$fresh_archive" > "$out/mutated-hash.out" 2> "$out/mutated-hash.err"; then
    fail 'mutated archive reused a cached receipt'
fi

echo 'PASS: parallel packages, dependency order, one install per database, blocking, resume and SIGTERM drain'
