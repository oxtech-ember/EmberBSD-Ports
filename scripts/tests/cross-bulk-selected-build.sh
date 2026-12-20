#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Copyright (c) 2026 EmberBSD contributors.
# A selected build holds the shared state lock across dependency ordering and
# package scheduling, refuses active writers before querying, and never runs
# the build after a failed order pass.
set -eu
[ "$#" = 1 ] || { echo 'Usage: cross-bulk-selected-build.sh NEW_OUTPUT' >&2; exit 2; }
out=$1
case "$out" in /*) ;; *) echo 'NEW_OUTPUT must be absolute' >&2; exit 2 ;; esac
case "$out" in *[!A-Za-z0-9_./-]*) echo 'Use simple paths.' >&2; exit 2 ;; esac
[ ! -e "$out" ] || exit 2
ports=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)
selected_shell=${CROSS_BULK_TEST_SHELL:-$(command -v sh)}
host_python=${CROSS_BULK_TEST_HOST_PYTHON:?Select the SDK host Python}
: "${CROSS_BULK_TEST_SDK_SOURCE:?Set CROSS_BULK_TEST_SDK_SOURCE to the selected SDK source}"
sdk_source=$CROSS_BULK_TEST_SDK_SOURCE
mkdir -p "$out/tree/pkgtools/pkg_install" "$out/tree/cat/app" \
    "$out/tree/cat/dep" "$out/tree/cat/fail" "$out/packages/All" \
    "$out/native-db" "$out/target-db" "$out/state/logs" "$out/sdk/scripts"
ln -s "$CROSS_BULK_TEST_SDK_SOURCE/src" "$out/sdk/src"
ln -s "$CROSS_BULK_TEST_SDK_SOURCE/scripts/prefix-lock.py" "$out/sdk/scripts/prefix-lock.py"
# Use real stage locking and process supervision. Only CPU capacity is fixed.
cat > "$out/sdk/scripts/resolve-jobs.py" <<'PY'
from pathlib import Path
with Path(__file__).with_name('cpu-calls').open('a') as output:
    print('resolve', file=output)
print(2)
PY
: > "$out/mk.conf"
for p in app dep fail; do : > "$out/tree/cat/$p/Makefile"; done
: > "$out/tree/pkgtools/pkg_install/Makefile"
mkdir -p "$out/tree/mk"
cat > "$out/pkg_info" <<'WRAP'
#!/bin/sh
db=$2
shift 2
case "$1" in
    -e) [ -f "$db/$2/+CONTENTS" ] || exit 1; echo "$2" ;;
    -q) case "$3" in /*) cat "$3" ;; *) cat "$db/$3/+CONTENTS" ;; esac ;;
    *) exit 1 ;;
esac
WRAP
cat > "$out/bmake" <<WRAP
#!/bin/sh
out=$out
if [ "\${CHECK_AWK_FALLBACK:-no}" = yes ]; then
    printf '%s\\n' "\${CROSS_BULK_ENV_IDENTITY:-}" > "$out/awk-env-identity"
    exit 1
fi
dir= target= varname= varnames= cross=no native_pkg_add= stage_pkgfile=
cache=no fresh_makevars=no
for arg do
    case "\$arg" in
        PBULK_CACHE_DIRECTORY=*) cache=yes ;;
        _MAKEVARS_MK=defined) fresh_makevars=yes ;;
        USE_CROSS_COMPILE=no) cross=yes ;;
        NATIVE_PKG_ADD_CMD=*) native_pkg_add=\${arg#NATIVE_PKG_ADD_CMD=} ;;
        STAGE_PKGFILE=*) stage_pkgfile=\${arg#STAGE_PKGFILE=} ;;
        VARNAME=*) varname=\${arg#VARNAME=} ;;
        VARNAMES=*) varnames=\${arg#VARNAMES=} ;;
        *=*) ;;
        -C) ;;
        *) ;;
    esac
done
while [ "\$#" -gt 0 ]; do
    case "\$1" in
        -C) dir=\$2; shift 2 ;;
        -V) varnames="\$varnames \$2"; target=query; shift 2 ;;
        VARNAME=*) varname=\${1#VARNAME=}; shift ;;
        VARNAMES=*) varnames=\${1#VARNAMES=}; shift ;;
        STAGE_PKGFILE=*) stage_pkgfile=\${1#STAGE_PKGFILE=}; shift ;;
        USE_CROSS_COMPILE=no) cross=yes; shift ;;
        _DEPENDS_FILE=*) depfile=\${1#*=}; shift ;;
        _RDEPENDS_FILE=*) resolved=\${1#*=}; shift ;;
        *=*) shift ;;
        *) target=\$1; shift ;;
    esac
done
pkg=\${dir##*/}
printf '%s %s\\n' "\$dir" "\$target" >> "$out/calls"
printf '%s %s %s\\n' "\$cache" "\$target" "\$pkg" >> "$out/cache-calls"
case "\$target" in
    show-var)
        case "\$varname" in
            EMBERBSD_NATIVE_TOOLSET_VERIFIED) echo fake ;;
            EMBERBSD_HOST_PYTHON) echo "$host_python" ;;
            EMBERBSD_SDK_SOURCE) echo "$out/sdk" ;;
            PACKAGES) echo "$out/packages" ;;
            PKG_INFO) if [ "\$cross" = yes ]; then echo "$out/pkg_info -K $out/native-db"; else echo "$out/pkg_info -K $out/target-db"; fi ;;
            HOST_PKG_INFO) echo "$out/pkg_info -K $out/native-db" ;;
            PKG_ADMIN) echo "$out/pkg_admin" ;;
            NATIVE_PKG_ADD_CMD) echo "$out/pkg_add" ;;
            _PKG_DBDIR) echo "$out/target-db" ;;
            _HOST_PKG_DBDIR) echo "$out/native-db" ;;
            CROSSTARGETSETTINGS|DISTDIR) echo ;;
            *) echo ;;
        esac ;;
    query)
        for v in \$varnames; do
            case "\$v" in
                '\${USE_TOOLS}') echo ;;
                '\${WRKDIR}') echo "$out/work/cat/\$pkg" ;;
                '\${_COOKIE.tools}') echo "$out/work/cat/\$pkg/.tools_done" ;;
            esac
        done ;;
    show-vars)
        if [ "\${SLOW_ORDER:-no}" = yes ] && [ "\$pkg" = app ]; then
            : > "$out/order-worker-active"
            sleep 0.5
            : > "$out/order-worker-drained"
        fi
        if [ "\$pkg" = fail ]; then
            echo 'simulated unreadable dependency metadata' >&2
            exit 1
        fi
        for v in \$varnames; do
            case "\$v" in
                PACKAGES) echo "$out/packages" ;;
                PKG_INFO) if [ "\$cross" = yes ]; then echo "$out/pkg_info -K $out/native-db"; else echo "$out/pkg_info -K $out/target-db"; fi ;;
                HOST_PKG_INFO) echo "$out/pkg_info -K $out/native-db" ;;
                NATIVE_PKG_ADD_CMD) echo "$out/pkg_add" ;;
                _PKG_DBDIR) echo "$out/target-db" ;;
                _HOST_PKG_DBDIR) echo "$out/native-db" ;;
                OPSYS) echo NetBSD ;;
                MACHINE_ARCH) echo aarch64 ;;
                MACHINE_GNU_PLATFORM) echo aarch64--netbsd ;;
                EMBERBSD_HOST_PYTHON) echo "$host_python" ;;
                EMBERBSD_SDK_SOURCE) echo "$out/sdk" ;;
                PKG_SKIP_REASON) echo ;;
                DEPENDS)
                    case "\$pkg" in
                        app) echo 'dep>=1:../../cat/dep' ;;
                        other-user) echo 'other>=1:../../cat/other' ;;
                        *) echo ;;
                    esac ;;
                TOOL_DEPENDS) if [ -f "$out/add-tool-dep" ] && { [ "\$pkg" = app ] || [ "\$pkg" = dep ] || [ "\$pkg" = source ]; }; then echo 'tool>=1:../../cat/tool'; elif [ -f "$out/add-native-parent" ] && [ "\$pkg" = tool ]; then echo 'toold>=1:../../cat/toold'; else echo ; fi ;;
                BUILD_DEPENDS)
                    if [ -f "$out/add-target-build-dep" ] && { [ "\$pkg" = app ] || [ "\$pkg" = source ]; }; then
                        echo 'probe>=1:../../cat/probe dep>=1:../../cat/dep'
                    else echo; fi ;;
                BOOTSTRAP_DEPENDS) echo ;;
                PKGBASE) echo "\$pkg" ;;
                PKGNAME) echo "\$pkg-1.0" ;;
                PKGVERSION_NOREV) echo 1.0 ;;
                PKGFILE) echo "$out/packages/All/\$pkg-1.0.tgz" ;;
                WRKDIR) echo "$out/work/cat/\$pkg" ;;
                WRKOBJDIR) echo "$out/work" ;;
                .MAKE.MAKEFILES) echo "\$dir/Makefile" ;;
                .CURDIR) echo "\$dir" ;;
                *) echo ;;
            esac
        done ;;
    *.rdepends|*.depends)
        : > "\$depfile"
        : > "\$resolved"
        if [ "\$pkg" = app ]; then
            provider=dep
            if [ -f "$out/new-provider" ] && { [ "\$fresh_makevars" = yes ] || [ ! -f "$out/work/cat/app/.configure_makevars.mk" ]; }; then
                provider=replacement
            fi
            printf 'full\t%s>=1\t../../cat/%s\n' "\$provider" "\$provider" > "\$depfile"
            printf 'full\t%s>=1\t%s-1.0\n' "\$provider" "\$provider" > "\$resolved"
        fi ;;
    clean) rm -rf "$out/work/cat/\$pkg"; echo "TARGET clean" >> "$out/targets" ;;
    real-package-install)
        [ -n "\$stage_pkgfile" ] && [ -f "\$stage_pkgfile" ] || { echo 'missing staged package archive' >&2; exit 1; }
        echo 'TARGET real-package-install' >> "$out/targets"
        db="$out/target-db"
        [ "\$cross" != yes ] || db="$out/native-db"
        mkdir -p "\$db/\$pkg-1.0"
        cp "\$stage_pkgfile" "\$db/\$pkg-1.0/+CONTENTS"
        echo OPSYS=NetBSD > "\$db/\$pkg-1.0/+BUILD_INFO" ;;
    depends-clean|_package-clean) echo "TARGET \$target" >> "$out/targets" ;;
    replace) echo "TARGET \$target" >> "$out/targets" ;;
    install|package|package-install)
        if [ "\$pkg" = tool ] && [ -f "$out/break-tool" ]; then
            echo 'fixture: deliberately broken build-only tool' >&2
            exit 1
        fi
        [ -d "$out/state/build.lock" ] || echo "\$pkg" >> "$out/missing-build-lock"
        echo "TARGET \$target" >> "$out/targets"
        work="$out/work/cat/\$pkg"
        db="$out/target-db"
        [ "\$cross" != yes ] || db="$out/native-db"
        mkdir -p "\$work" "$out/packages/All" "\$db/\$pkg-1.0"
        had_package_cookie=no
        [ ! -f "\$work/.package_done" ] || had_package_cookie=yes
        for phase in extract configure build install package; do echo "\$pkg-1.0" > "\$work/.\${phase}_done"; done
        : > "\$work/.depends"
        : > "\$work/.rdepends"
        if [ "\$had_package_cookie" = no ]; then
            # A registration names its prefix, the parent of its database.
            printf '@cwd %s\n@name %s-1.0\n' "$out" "\$pkg" > "$out/packages/All/\$pkg-1.0.tgz"
            if [ "\$pkg" = app ]; then
                printf 'full\tdep>=1\t../../cat/dep\n' > "\$work/.depends"
                printf 'full\tdep>=1\tdep-1.0\n' > "\$work/.rdepends"
                echo '@pkgdep dep>=1' >> "$out/packages/All/\$pkg-1.0.tgz"
            fi
            echo "\$pkg" >> "$out/archive-generations"
        fi
        # Fail once after the objects exist: the failed package keeps its WRKDIR.
        if [ "\$pkg" = app ] && [ -f "$out/fail-app" ]; then rm "$out/fail-app"; exit 1; fi
        # A leaf is only packaged.
        [ "\$target" != package ] || exit 0
        if [ -f "$out/prefix-busy-mode" ]; then
            rc=0
            "\$native_pkg_add" -K "$out/target-db" "$out/packages/All/\$pkg-1.0.tgz" || rc=\$?
            printf 'cat/%s %s\n' "\$pkg" "\$rc" >> "$out/pkg-add-attempts"
            if [ "\$rc" -eq 75 ] && [ -f "$out/release-on-defer" ]; then
                : > "$out/release-reader"
                while [ ! -f "$out/reader-gone" ]; do sleep 0.05; done
            fi
            [ "\$rc" -eq 0 ] || exit "\$rc"
        fi
        cp "$out/packages/All/\$pkg-1.0.tgz" "\$db/\$pkg-1.0/+CONTENTS"
        if [ "\$pkg" = toold ] && [ "\$cross" = yes ]; then
            printf '@cwd %s\\n@name %s-1.0\\nbin/toold\\n' "$out" "\$pkg" > "\$db/\$pkg-1.0/+CONTENTS"
        fi
        echo OPSYS=NetBSD > "\$db/\$pkg-1.0/+BUILD_INFO" ;;
    *) echo "unknown target: \$target" >&2; exit 2 ;;
esac
WRAP
chmod +x "$out/pkg_info" "$out/bmake"
: > "$out/pkg_add"
chmod +x "$out/pkg_add"
cat > "$out/pkg_admin" <<'WRAPPER'
#!/bin/sh
case "$1" in
    pmatch) [ "$2" = 'toold>=1' ] && [ "$3" = 'toold-1.0' ] ;;
    rebuild-tree) exit 0 ;;
    *) exit 2 ;;
esac
WRAPPER
chmod +x "$out/pkg_admin"
: > "$out/missing-build-lock"
printf '%s\n' cat/app > "$out/roots"
[ "${CROSS_BULK_TEST_SETUP_ONLY:-no}" != yes ] || exit 0

fail() { echo "FAIL: $*" >&2; exit 1; }

# An existing writer lock refuses both graph replacement and combined build
# before bmake or any state file is changed.
printf '%s\n' 'cat/old' > "$out/state/order"
printf '%s\n' 'cat/old cat/old' > "$out/state/edges"
printf '%s\n' 'cat/old cat/old-1.0 old-hash' > "$out/state/done"
mkdir "$out/state/build.lock"
printf '%s\n' "$$" > "$out/state/build.lock/pid"
cp "$out/state/order" "$out/order.before"
cp "$out/state/edges" "$out/edges.before"
cp "$out/state/done" "$out/done.before"
: > "$out/calls"
for mode in order selected-order selected-build; do
    rc=0
    env BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
        CROSS_BULK_SHELL="$selected_shell" \
        "$selected_shell" "$ports/scripts/cross-bulk.sh" "$mode" "$out/roots" "$out/state" \
        > "$out/locked-$mode.log" 2>&1 || rc=$?
    [ "$rc" -eq 2 ] || fail "$mode ignored the active writer lock (status $rc)"
    grep -q 'Another build' "$out/locked-$mode.log" || fail "$mode lock refusal was unclear"
done
cmp -s "$out/state/order" "$out/order.before" || fail 'locked planning replaced STATE/order'
cmp -s "$out/state/edges" "$out/edges.before" || fail 'locked planning replaced STATE/edges'
cmp -s "$out/state/done" "$out/done.before" || fail 'locked planning changed STATE/done'
[ ! -s "$out/calls" ] || fail 'locked planning queried bmake'
rm -rf "$out/state/build.lock"

# A signal during order waits for the synchronous xargs frontier to drain;
# the shared lock is removed only after the dependency-query child is done.
rm -f "$out/order-worker-active" "$out/order-worker-drained"
env BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    SLOW_ORDER=yes CROSS_BULK_JOBS=1 CROSS_BULK_SHELL="$selected_shell" \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" order "$out/roots" "$out/state" \
    > "$out/order-signal.log" 2>&1 &
order_pid=$!
i=0
while [ ! -e "$out/order-worker-active" ] && [ "$i" -lt 100 ]; do
    sleep 0.05
    i=$((i + 1))
done
[ -e "$out/order-worker-active" ] || fail 'order query worker did not start'
kill -TERM "$order_pid"
rc=0
wait "$order_pid" || rc=$?
[ "$rc" -eq 143 ] || fail "signalled order exited $rc, expected 143"
[ -e "$out/order-worker-drained" ] || fail 'order released before its query worker drained'
[ ! -e "$out/state/build.lock" ] || fail 'drained order left its state lock'

# If xargs itself reports signal termination, keep the lock because its
# descendants may still be running outside the controller's wait path.
mkdir -p "$out/fake-bin"
cat > "$out/fake-bin/xargs" <<WRAP
#!/bin/sh
(sleep 0.5; : > "$out/xargs-late-child") </dev/null >/dev/null 2>&1 &
exit 143
WRAP
chmod +x "$out/fake-bin/xargs"
rm -f "$out/xargs-late-child"
rc=0
env PATH="$out/fake-bin:$PATH" BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_JOBS=1 CROSS_BULK_SHELL="$selected_shell" \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" order "$out/roots" "$out/state" \
    > "$out/xargs-signal.log" 2>&1 || rc=$?
[ "$rc" -eq 143 ] || fail "interrupted xargs status was lost: $rc"
[ -d "$out/state/build.lock" ] || fail 'interrupted xargs released the lock before descendants were known drained'
i=0
while [ ! -e "$out/xargs-late-child" ] && [ "$i" -lt 100 ]; do
    sleep 0.05
    i=$((i + 1))
done
[ -e "$out/xargs-late-child" ] || fail 'interrupted-xargs child did not finish'
rm -rf "$out/state/build.lock"

# A curated native prefix can expose BSD nawk without an awk basename. The
# controller must compute the environment identity through that selected
# implementation, without depending on another PATH directory.
mkdir -p "$out/no-awk-bin"
"$host_python" - "$out/no-awk-bin" <<'PY'
from pathlib import Path
from shutil import which
import sys

for tool in "env sort shasum rm mkdir rmdir printf tsort dirname".split():
    executable = which(tool)
    if executable is None:
        sys.exit(f"test host lacks {tool}")
    (Path(sys.argv[1]) / tool).symlink_to(Path(executable).absolute())
PY
nawk_path=$(command -v nawk || command -v awk) || fail 'test host lacks an awk-compatible implementation'
ln -s "$nawk_path" "$out/no-awk-bin/nawk"
[ ! -e "$out/no-awk-bin/awk" ] || fail 'curated PATH unexpectedly contains awk'
rm -f "$out/awk-env-identity"
rc=0
env PATH="$out/no-awk-bin" CHECK_AWK_FALLBACK=yes \
    BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" selected-order "$out/roots" "$out/state" \
    > "$out/nawk-fallback.log" 2>&1 || rc=$?
[ "$rc" -eq 2 ] || fail "selected nawk probe exited $rc instead of reaching the deliberate bmake failure"
awk_identity=$(cat "$out/awk-env-identity")
[ "${#awk_identity}" -eq 64 ] || fail 'selected nawk did not produce the environment digest'
case "$awk_identity" in *[!0-9a-f]*) fail 'selected nawk produced a malformed environment digest' ;; esac
grep -q 'native host prefix selection failed verification' "$out/nawk-fallback.log" ||
    fail 'selected nawk probe did not reach the deliberate bmake failure'
[ ! -e "$out/state/build.lock" ] || fail 'nawk probe left its state lock'

# The successful selected path resolves only its requested closure.
env BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_VARS_CACHE=no \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" selected-order "$out/roots" "$out/state" \
    > "$out/selected-order.log" 2>&1 || fail "selected-order failed: $(cat "$out/selected-order.log")"
grep -q '^Target: NetBSD aarch64 (aarch64--netbsd)$' "$out/selected-order.log" || fail 'selected-order omitted target identity'
grep -q '^Selected roots: 1$' "$out/selected-order.log" || fail 'selected-order reported the wrong root count'
grep -q '^Dependency closure: 2 packages (2 target, 0 native)$' "$out/selected-order.log" || fail 'selected-order reported the wrong closure'

# Request automatic capacity for both cold planning and execution.
: > "$out/sdk/scripts/cpu-calls"
env BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_JOBS= \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" selected-build "$out/roots" "$out/state" \
    > "$out/selected.log" 2>&1 || fail "selected-build failed: $(cat "$out/selected.log")"
[ "$(cat "$out/sdk/scripts/cpu-calls")" = resolve ] || fail 'expected one CPU query for selected-build'
for node in cat/dep cat/app; do
    grep -Fqx "$node: local=no-archive S3=client-unavailable" "$out/selected.log" ||
        fail "the cold build did not explain the cache miss for $node"
done
if [ -x "${host_python%/*/*}/bin/ccache" ]; then
    grep -Eq '^ccache \(shared\): hits=[0-9]+ misses=[0-9]+$' "$out/selected.log" ||
        fail 'the build did not report shared ccache counters'
fi
grep -qx 'cat/dep' "$out/state/order" || fail 'selected order omitted transitive dependency'
grep -qx 'cat/app' "$out/state/order" || fail 'selected order omitted requested package'
[ "$(wc -l < "$out/state/order" | tr -d ' ')" -eq 2 ] || fail 'selected order included packages outside the closure'
[ -s "$out/targets" ] || fail 'selected build did not build its new closure'
for pkg in dep app; do
    [ -f "$out/target-db/$pkg-1.0/+CONTENTS" ] ||
        fail "selected-build did not install closure package $pkg"
done
target_count=$(wc -l < "$out/targets" | tr -d ' ')
[ "$target_count" -gt 0 ] || fail 'selected build did not run package targets'
[ ! -s "$out/missing-build-lock" ] || fail "worker EXIT trap released the parent lock: $(cat "$out/missing-build-lock")"
grep -q '^yes show-vars ' "$out/cache-calls" || fail 'order did not use its PBULK options cache'
grep -q '^no show-vars ' "$out/cache-calls" || fail 'build did not query installed package metadata outside the order cache'

# The same selected closure is planned again, but accepted packages stay done.
env BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" \
    CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" selected-build "$out/roots" "$out/state" \
    > "$out/selected-again.log" 2>&1 || fail "second selected-build failed: $(cat "$out/selected-again.log")"
[ "$(wc -l < "$out/targets" | tr -d ' ')" -eq "$target_count" ] ||
    fail 'second selected build rebuilt accepted packages'
[ ! -e "$out/state/build.lock" ] || fail 'selected build left its state lock'

# Without a local archive and key record, the signed archive of the reuse key
# comes from signed current through the selected SDK (s3-release.py
# fetch-reuse) and nothing builds. This stand-in SDK serves the saved archive
# for the recorded key only.
app_key=$(grep -l '^app-1.0 ' "$out"/packages/reuse-keys/*) || fail 'app has no reuse key record'
app_key=${app_key##*/}
cp "$out/packages/All/app-1.0.tgz" "$out/signed-app.tgz"
app_sha=$(shasum -a 256 "$out/signed-app.tgz" | cut -d' ' -f1)
cat > "$out/sdk/scripts/s3-release.py" <<SDK
import json, os, shutil, sys
args = sys.argv[1:]
value = lambda name: args[args.index(name) + 1]
open('$out/signed-sdk-called', 'a').close()
assert '--channel' not in args
if 'fetch' in args:
    os.makedirs(value('--output') + '/repo')
    assert '--list-reuse-keys' in args
    print('0' * 64 if os.path.exists('$out/omit-signed') else '$app_key')
elif value('--reuse-key') != '$app_key':
    open('$out/unlisted-key-fetched', 'w').close()
    sys.exit(4)
else:
    shutil.copyfile('$out/signed-app.tgz', value('--output'))
    print(json.dumps({'pkgname': 'app-1.0', 'sha256': '$app_sha'}))
SDK
rm "$out/packages/All/app-1.0.tgz" "$out/packages/reuse-keys/$app_key" "$out/state/source-inputs/cat_app"
: > "$out/targets"
unset CROSS_BULK_TARGET_CHANNEL
env BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" selected-build "$out/roots" "$out/state" \
    > "$out/selected-signed.log" 2>&1 || fail "signed reuse build failed: $(cat "$out/selected-signed.log")"
[ ! -s "$out/state/reuse-misses" ] || fail 'a signed hit retained stale miss reasons'
grep -q 'took signed app-1.0 of its reuse key from current' "$out/state/logs/cat_app.log" ||
    fail "the signed archive of the reuse key was not taken: $(cat "$out/selected-signed.log")"
! grep -Fqx 'TARGET package' "$out/targets" || fail 'a package with a signed archive of its key was built'
cmp -s "$out/signed-app.tgz" "$out/packages/All/app-1.0.tgz" || fail 'the signed archive was not kept'
[ "$(cat "$out/packages/reuse-keys/$app_key")" = "app-1.0 $app_sha" ] || fail 'the signed archive was not recorded'
[ ! -e "$out/unlisted-key-fetched" ] || fail 'a key that no snapshot catalog records was looked up'
grep -qx 'cat/app signed-current' "$out/state/reuse" || fail 'no signed reuse in the summary'
grep -qx "$app_key $app_sha" "$out/packages/reuse-by-name/app-1.0" || fail 'producer key not indexed'

# A damaged archive can use the same signed key. Keep the local key record.
printf 'changed\n' > "$out/packages/All/app-1.0.tgz"
: > "$out/targets"
env BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_TARGET_CHANNEL=current CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" selected-build "$out/roots" "$out/state" \
    > "$out/repair.log" 2>&1 || fail "archive recovery failed: $(cat "$out/repair.log")"
grep -qx 'cat/app signed-current' "$out/state/reuse" || fail 'did not replace a damaged local archive'
cmp -s "$out/signed-app.tgz" "$out/packages/All/app-1.0.tgz" || fail 'wrong replacement archive'
! grep -Fqx 'TARGET package' "$out/targets" || fail 'rebuilt a recoverable package'

# An explicit retired channel skips the signed cache and reports the reason.
rm "$out/signed-sdk-called"
printf 'changed\n' > "$out/packages/All/app-1.0.tgz"
env BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_TARGET_CHANNEL=trunk CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" selected-build "$out/roots" "$out/state" \
    > "$out/retired-channel.log" 2>&1 || fail "retired channel fallback failed: $(cat "$out/retired-channel.log")"
[ ! -e "$out/signed-sdk-called" ] || fail 'retired channel contacted the signed cache'
grep -q '^cat/app: local=.* S3=unsupported-target-channel$' "$out/retired-channel.log" ||
    fail 'the build did not explain the retired channel cache miss'
: > "$out/omit-signed"

# A retained pre-change provider list cannot vouch for existing objects.
# An explicit, scoped clean and ordinary compile establishes both receipts.
# A successful package retires its WRKDIR, so a failed build of app leaves the
# retained objects (the fixture fails once after they exist).
legacy_app=$out/work/cat/app
build_existing_order()
{
    env BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
        CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
        "$selected_shell" "$ports/scripts/cross-bulk.sh" build "$out/state/order" "$out/state" \
        > "$out/legacy.log" 2>&1
}
retain_app_objects()
{
    rm "$out/state/source-inputs/cat_app"
    # Without its reuse key record the archive is not current.
    grep -l '^app-1.0 ' "$out"/packages/reuse-keys/* | xargs rm
    : > "$out/fail-app"
    if build_existing_order; then fail 'the failing app build succeeded'; fi
    [ -d "$legacy_app" ] || fail 'a failed build lost the WRKDIR of app'
}
retain_app_objects
rm "$legacy_app/.cross-bulk-providers"
printf 'pre-change object\n' > "$legacy_app/retained.o"
if build_existing_order; then fail 'unproven legacy objects were reused'; fi
grep -q 'kept stage has no evidence' "$out/state/logs/cat_app.worker.log" || fail 'legacy refusal lost its reason'
[ "$(cat "$legacy_app/retained.o")" = 'pre-change object' ] || fail 'legacy refusal removed objects'
"$out/bmake" -C "$out/tree/cat/app" clean
: > "$out/targets"
build_existing_order || fail "ordinary legacy rebuild: $(cat "$out/legacy.log")"
grep -q '^cat/app: local=.* S3=key-not-in-catalog$' "$out/legacy.log" ||
    fail 'the build did not explain a missing catalog key'
[ ! -e "$out/unlisted-key-fetched" ] || fail 'a missing key triggered a download'
rm "$out/sdk/scripts/s3-release.py"
read -r _ _ _ app_providers < "$out/state/source-inputs/cat_app" || app_providers=
[ -n "$app_providers" ] || fail 'ordinary rebuild did not establish provider and archive evidence'
[ ! -e "$legacy_app" ] || fail 'the successful rebuild kept its WRKDIR'
# app is a leaf of the order: it is only packaged.
grep -Fqx 'TARGET package' "$out/targets" || fail 'ordinary rebuild did not compile/package'
: > "$out/targets"
# Ordinary nodes also run with shared staging explicitly disabled. Cleanup
# leaves the WRKDIR of a reused done package alone.
mkdir -p "$legacy_app"
: > "$legacy_app/kept"
(CROSS_BULK_SHARED_BUILD=no build_existing_order) ||
    fail "post-migration reuse: $(cat "$out/legacy.log")"
[ ! -s "$out/targets" ] || fail 'post-migration run repeated package work'
[ -f "$legacy_app/kept" ] || fail 'cleanup removed the WRKDIR of a reused package'
rm -rf "$legacy_app"

# The kept phase cache can still name the old provider after selection changed.
# Both the completed archive and the retained objects must use a fresh resolver.
retain_app_objects
: > "$out/targets"
mkdir "$out/target-db/replacement-1.0"
printf '@cwd %s\n@name replacement-1.0\n' "$out" > "$out/target-db/replacement-1.0/+CONTENTS"
echo 'OPSYS=NetBSD' > "$out/target-db/replacement-1.0/+BUILD_INFO"
: > "$legacy_app/.configure_makevars.mk"
: > "$out/new-provider"
printf 'keep the old object\n' > "$legacy_app/retained.o"
if build_existing_order; then fail 'old phase provider concealed a changed source dependency'; fi
grep -q 'dependency metadata changed' "$out/state/logs/cat_app.worker.log" || fail 'missing changed-provider refusal'
[ ! -s "$out/targets" ] && [ -s "$legacy_app/retained.o" ] || fail 'changed provider reused or cleaned the old objects'
rm "$out/new-provider"

# If dependency ordering fails, selected-build must stop before package targets.
: > "$out/targets"
printf '%s\n' cat/fail > "$out/roots"
rc=0
env BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
    CROSS_BULK_SHELL="$selected_shell" \
    CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
    "$selected_shell" "$ports/scripts/cross-bulk.sh" selected-build "$out/roots" "$out/state" \
    > "$out/order-failure.log" 2>&1 || rc=$?
[ "$rc" -ne 0 ] || fail 'selected-build ignored dependency-order failure'
[ ! -s "$out/targets" ] || fail 'selected-build started package work after order failure'
[ ! -e "$out/state/build.lock" ] || fail 'failed selected-build left its state lock'

# A foreign SDK reader makes pkg_add return EX_TEMPFAIL. Keep it through the
# retry so build returns 75 without poisoning failed/blocked, then rerun the
# saved selection after release. The independent package must still stage.
# other-user needs other, so other is installed, not only packaged.
rm -rf "$out/state" "$out/target-db" "$out/native-db" "$out/packages" "$out/work"
mkdir -p "$out/state/logs" "$out/target-db" "$out/native-db" "$out/packages/All" "$out/work"
mkdir -p "$out/tree/cat/other" "$out/tree/cat/other-user"
: > "$out/tree/cat/other/Makefile"
: > "$out/tree/cat/other-user/Makefile"
: > "$out/prefix-busy-mode"
: > "$out/targets"
: > "$out/pkg-add-attempts"
: > "$out/archive-generations"
printf '%s\n' cat/app cat/other-user > "$out/roots"
printf '#!/bin/sh\nexit 0\n' > "$out/pkg_add"
chmod +x "$out/pkg_add"
"$host_python" -B -E -S "$sdk_source/scripts/prefix-lock.py" read \
    --database "$out/target-db" -- "$selected_shell" -c \
    'touch "$1"; while [ ! -e "$2" ]; do sleep 0.05; done' \
    prefix-busy-reader "$out/reader-ready" "$out/release-reader" \
    > "$out/reader.log" 2>&1 &
reader_pid=$!
busy_cleanup()
{
    : > "$out/release-reader"
    kill "$reader_pid" 2>/dev/null || :
    wait "$reader_pid" 2>/dev/null || :
    "$host_python" -B -E -S "$sdk_source/scripts/prefix-lock.py" write \
        --database "$out/target-db" -- /usr/bin/true >/dev/null 2>&1 || :
}
trap busy_cleanup EXIT HUP INT TERM
i=0
while [ ! -e "$out/reader-ready" ] && kill -0 "$reader_pid" 2>/dev/null && [ "$i" -lt 200 ]; do
    sleep 0.05
    i=$((i + 1))
done
[ -e "$out/reader-ready" ] || fail 'real SDK prefix reader did not start'

run_selected()
{
    env BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
        CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
        "$selected_shell" "$ports/scripts/cross-bulk.sh" selected-build "$out/roots" "$out/state"
}

# Pending receipts expire when the input digest or package identity changes.
pending_fixture=$out/pending-helper-fixture
mkdir -p "$pending_fixture/state" "$pending_fixture/work" "$pending_fixture/packages"
printf 'fixture archive\n' > "$pending_fixture/packages/other-1.0.tgz"
pending_digest=0000000000000000000000000000000000000000000000000000000000000000
printf 'cross-bulk-inputs-v1 %s\n' "$pending_digest" > "$pending_fixture/work/.cross-bulk-start-inputs"
"$host_python" -B -E -S "$ports/scripts/cross-bulk-package-receipt.py" \
    "$pending_fixture/first" cat/other other-1.0 "$pending_fixture/packages/other-1.0.tgz" > /dev/null
"$host_python" -B -E -S "$ports/scripts/cross-bulk-pending-archive.py" save \
    "$pending_fixture/state" cat_other cat/other other-1.0 \
    "$pending_fixture/packages/other-1.0.tgz" "$pending_fixture/work" "$pending_digest" \
    "$pending_fixture/first"
stale_digest=1111111111111111111111111111111111111111111111111111111111111111
[ "$("$host_python" -B -E -S "$ports/scripts/cross-bulk-pending-archive.py" restore \
    "$pending_fixture/state" cat_other cat/other other-1.0 \
    "$pending_fixture/packages/other-1.0.tgz" "$pending_fixture/work" "$stale_digest" \
    "$pending_fixture/stale-input")" = stale ] || fail 'changed build inputs reused a pending archive'
"$host_python" -B -E -S "$ports/scripts/cross-bulk-package-receipt.py" \
    "$pending_fixture/first" cat/other other-1.0 "$pending_fixture/packages/other-1.0.tgz" > /dev/null
"$host_python" -B -E -S "$ports/scripts/cross-bulk-pending-archive.py" save \
    "$pending_fixture/state" cat_other cat/other other-1.0 \
    "$pending_fixture/packages/other-1.0.tgz" "$pending_fixture/work" "$pending_digest" \
    "$pending_fixture/first"
[ "$("$host_python" -B -E -S "$ports/scripts/cross-bulk-pending-archive.py" restore \
    "$pending_fixture/state" cat_other cat/other other-2.0 \
    "$pending_fixture/packages/other-1.0.tgz" "$pending_fixture/work" "$pending_digest" \
    "$pending_fixture/stale-name")" = stale ] || fail 'changed package version reused a pending archive'

rc=0
run_selected > "$out/prefix-busy.log" 2>&1 || rc=$?
[ "$rc" -eq 75 ] || fail "busy selected-build exited $rc instead of 75"
grep -q '^cat/dep 75$' "$out/pkg-add-attempts" || fail 'SDK writer did not return 75 for cat/dep'
grep -q '^cat/other 75$' "$out/pkg-add-attempts" || fail 'SDK writer did not cover the independent target'
[ -f "$out/packages/All/other-1.0.tgz" ] || fail 'independent package did not reach package creation'
for key in cat_dep cat_other; do
    [ -f "$out/state/pending-archives/$key.json" ] ||
        fail "$key lost its verified pending archive after the writer probe stayed busy"
done
[ ! -f "$out/state/source-inputs/cat_other" ] ||
    fail 'a deferred package install wrote source-inputs before registration'
grep -q '^other$' "$out/archive-generations" || fail 'fixture did not create the deferred package archive'
printf '%s\n' "$(shasum -a 256 "$out/packages/All/other-1.0.tgz")" > "$out/other-before-resume.sha256"
if grep -q '^TARGET _package-clean$' "$out/targets"; then
    fail 'a deferred installation recreated a completed package archive'
fi
[ ! -s "$out/state/failed" ] || fail 'transient package lock entered STATE/failed'
[ ! -s "$out/state/blocked" ] || fail 'transient package lock entered STATE/blocked'

: > "$out/release-reader"
wait "$reader_pid"
reader_pid=
run_selected > "$out/prefix-recovered.log" 2>&1 || {
    rc=$?
    echo "selected-build did not recover after release (status $rc)" >&2
    cat "$out/prefix-recovered.log" >&2
    exit 1
}
for path in cat/dep cat/app cat/other cat/other-user; do
    grep -q "^$path " "$out/state/done" || fail "$path did not finish after release"
done
# selected-build installs every node, including the requested leaves.
for pkg in dep app other other-user; do
    [ -s "$out/target-db/$pkg-1.0/+CONTENTS" ] ||
        fail "selected-build did not register $pkg after release"
done
for path in cat/dep cat/other; do
    grep -q "^$path 0$" "$out/pkg-add-attempts" || fail "$path dependency did not install after release"
done
[ "$(grep -c '^other$' "$out/archive-generations")" -eq 1 ] ||
    fail 'resuming a durable pending archive packaged cat/other twice'
shasum -a 256 "$out/packages/All/other-1.0.tgz" > "$out/other-after-resume.sha256"
cmp -s "$out/other-before-resume.sha256" "$out/other-after-resume.sha256" ||
    fail 'resuming changed the deferred archive bytes'
[ ! -e "$out/state/pending-archives/cat_other.json" ] ||
    fail 'successful registration retained its pending archive record'
[ ! -s "$out/state/failed" ] || fail 'recovery retained failed rows'
[ ! -s "$out/state/blocked" ] || fail 'recovery retained blocked rows'
[ ! -e "$out/state/build.lock" ] || fail 'recovery left the state lock'

# A reader can leave between a failed install and the last independent build.
# The next attempt must register the exact archive from the original receipt.
rm -rf "$out/state" "$out/target-db" "$out/native-db" "$out/packages" "$out/work"
mkdir -p "$out/state/logs" "$out/target-db" "$out/native-db" "$out/packages/All" "$out/work"
rm -f "$out/reader-ready" "$out/release-reader"
: > "$out/pkg-add-attempts"
: > "$out/archive-generations"
: > "$out/targets"
: > "$out/release-on-defer"
printf '%s\n' cat/other-user > "$out/roots"
(
    "$host_python" -B -E -S "$sdk_source/scripts/prefix-lock.py" read \
        --database "$out/target-db" -- "$selected_shell" -c \
        'touch "$1"; while [ ! -e "$2" ]; do sleep 0.05; done' \
        prefix-reader "$out/reader-ready" "$out/release-reader"
    : > "$out/reader-gone"
) &
reader_pid=$!
i=0
while [ ! -e "$out/reader-ready" ] && kill -0 "$reader_pid" 2>/dev/null && [ "$i" -lt 200 ]; do
    sleep 0.05
    i=$((i + 1))
done
[ -e "$out/reader-ready" ] || fail 'temporary SDK reader did not start'
run_selected > "$out/prefix-released-during-build.log" 2>&1 || fail 'same-run install retry did not recover'
wait "$reader_pid"
reader_pid=
rm -f "$out/release-on-defer"
printf 'cat/other 75\ncat/other 0\ncat/other-user 0\n' > "$out/expected-attempts"
cmp -s "$out/expected-attempts" "$out/pkg-add-attempts" || fail 'wrong install attempts after reader release'
if grep -q '^TARGET _package-clean$' "$out/targets"; then
    fail 'same-run install retry cleaned a completed archive'
fi
grep -q '^cat/other ' "$out/state/packaged" || fail 'same-run install retry lost its receipt'

# A changed archive under the same pending identity must fail before pkg_add.
rm -rf "$out/state" "$out/target-db" "$out/native-db" "$out/packages" "$out/work"
mkdir -p "$out/state/logs" "$out/target-db" "$out/native-db" "$out/packages/All" "$out/work"
rm -f "$out/reader-ready" "$out/release-reader"
: > "$out/pkg-add-attempts"
: > "$out/archive-generations"
: > "$out/targets"
: > "$out/prefix-busy-mode"
printf '%s\n' cat/other-user > "$out/roots"
"$host_python" -B -E -S "$sdk_source/scripts/prefix-lock.py" read \
    --database "$out/target-db" -- "$selected_shell" -c \
    'touch "$1"; while [ ! -e "$2" ]; do sleep 0.05; done' \
    prefix-corrupt-reader "$out/reader-ready" "$out/release-reader" \
    > "$out/corrupt-reader.log" 2>&1 &
reader_pid=$!
i=0
while [ ! -e "$out/reader-ready" ] && kill -0 "$reader_pid" 2>/dev/null && [ "$i" -lt 200 ]; do
    sleep 0.05
    i=$((i + 1))
done
[ -e "$out/reader-ready" ] || fail 'corrupt-archive SDK reader did not start'
rc=0
run_selected > "$out/pending-corrupt-first.log" 2>&1 || rc=$?
[ "$rc" -eq 75 ] || fail 'persistent writer did not defer the corrupt-archive fixture'
[ -f "$out/state/pending-archives/cat_other.json" ] || fail 'deferred archive has no durable identity'
printf 'changed bytes\n' >> "$out/packages/All/other-1.0.tgz"
: > "$out/release-reader"
wait "$reader_pid"
reader_pid=
rc=0
run_selected > "$out/pending-corrupt-resume.log" 2>&1 || rc=$?
[ "$rc" -eq 1 ] || fail 'changed archive bytes did not fail closed before installation'
grep -q 'pending-archive-integrity' "$out/state/failed" ||
    fail 'changed archive failure did not identify its pending receipt'
[ "$(grep -c '^cat/other 75$' "$out/pkg-add-attempts")" -eq 1 ] ||
    fail 'resume attempted pkg_add after the pending archive changed'
[ "$(grep -c '^TARGET package-install$' "$out/targets")" -eq 1 ] ||
    fail 'resume entered package-install after the pending archive changed'

# A pkg_add that itself returns 75 is an ordinary package failure, not a busy-prefix retry.
rm -rf "$out/state" "$out/target-db" "$out/native-db" "$out/packages" "$out/work"
mkdir -p "$out/state/logs" "$out/target-db" "$out/native-db" "$out/packages/All" "$out/work"
: > "$out/targets"
: > "$out/pkg-add-attempts"
printf '%s\n' cat/app > "$out/roots"
printf '#!/bin/sh\nexit 75\n' > "$out/pkg_add"
chmod +x "$out/pkg_add"
rc=0
run_selected > "$out/pkg-add-75.log" 2>&1 || rc=$?
[ "$rc" -eq 1 ] || fail "pkg_add's own 75 exited $rc instead of ordinary build failure"
grep -q '^cat/dep 75$' "$out/pkg-add-attempts" || fail 'fixture pkg_add did not return 75'
grep -q '^cat/dep ' "$out/state/failed" || fail "pkg_add's own 75 was deferred"
grep -q '^cat/app ' "$out/state/blocked" || fail 'failed dependency did not block cat/app'
[ ! -e "$out/state/build.lock" ] || fail 'pkg_add failure left the state lock'

echo "PASS: real prefix-lock busy recovered after release; pkg_add-owned 75 remained a failure"
