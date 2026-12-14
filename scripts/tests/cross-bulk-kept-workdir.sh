#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# A successful bulk build retires its work directory, so a package whose
# PKGREVISION changes later compiles again. A failed or interrupted build keeps
# its work directory with the inputs it started from: the retry resumes its
# objects, and a revision change on it preserves the objects and stops. A
# stage-local recovery (package-install, patch-refresh) works on such a kept
# directory, never writes a build-input record and leaves the next revision
# change stopped.
set -eu
[ "$#" = 1 ] || { echo 'Usage: cross-bulk-kept-workdir.sh NEW_OUTPUT' >&2; exit 2; }
out=$1
case "$out" in /*) ;; *) echo 'NEW_OUTPUT must be absolute' >&2; exit 2 ;; esac
case "$out" in *[!A-Za-z0-9_./-]*) echo 'Use simple paths.' >&2; exit 2 ;; esac
[ ! -e "$out" ] || exit 2
ports=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd -P)
selected_shell=${CROSS_BULK_TEST_SHELL:-$(command -v sh)}
host_python=${CROSS_BULK_TEST_HOST_PYTHON:?Select the SDK host Python}
: "${CROSS_BULK_TEST_SDK_SOURCE:?Set CROSS_BULK_TEST_SDK_SOURCE to the selected SDK source}"
mkdir -p "$out/tree/pkgtools/pkg_install" "$out/tree/cat/demo/patches" "$out/tree/mk/package" \
    "$out/packages/All" "$out/packages-native/All" "$out/native-db" "$out/target-db" \
    "$out/state/logs" "$out/sdk/scripts"
ln -s "$CROSS_BULK_TEST_SDK_SOURCE/src" "$out/sdk/src"
ln -s "$CROSS_BULK_TEST_SDK_SOURCE/scripts/prefix-lock.py" "$out/sdk/scripts/prefix-lock.py"
printf 'print(2)\n' > "$out/sdk/scripts/resolve-jobs.py"
: > "$out/mk.conf"
: > "$out/tree/pkgtools/pkg_install/Makefile"
printf '%s\n' '# shared infrastructure' > "$out/tree/mk/bsd.pkg.mk"
# The stage-local identity check of package-install: same or revision.
cat > "$out/tree/mk/package/repackage-metadata-check.py" <<'PY'
import sys
from pathlib import Path
work, current = Path(sys.argv[2]), sys.argv[5]
package = work / '.package_done'
print('same' if package.is_file() and package.read_text().strip() == current else 'revision')
PY
cat > "$out/tree/cat/demo/Makefile" <<'MK'
DISTNAME=	demo-1.0
PKGREVISION=	1
.include "../../mk/bsd.pkg.mk"
MK
printf '%s\n' '--- a/demo.c' '+++ b/demo.c' > "$out/tree/cat/demo/patches/patch-demo.c"
cat > "$out/pkg_info" <<'WRAP'
#!/bin/sh
exit 1
WRAP
cat > "$out/bmake" <<WRAP
#!/bin/sh
out=$out
dir= target= varname= varnames= native=no stage=no queries= fresh_makevars=no key_query=no
for a do echo "\$a" >> "$out/calls"; done
while [ "\$#" -gt 0 ]; do
    case "\$1" in
        -C) dir=\$2; shift 2 ;;
        -V) queries="\$queries \$2"; target=query; shift 2 ;;
        VARNAME=*) varname=\${1#VARNAME=}; shift ;;
        VARNAMES=*) varnames=\${1#VARNAMES=}; shift ;;
        USE_CROSS_COMPILE=no) native=yes; shift ;;
        _EMBER_STAGE_LOCAL_PACKAGE_INSTALL=yes) stage=yes; shift ;;
        _MAKEVARS_MK=defined) fresh_makevars=yes; shift ;;
        EMBERBSD_KEY_QUERY=yes) key_query=yes; shift ;;
        *=*) shift ;;
        *) target=\${target:+\$target }\$1; shift ;;
    esac
done
pkg=\${dir##*/}
rev=
[ ! -f "\$dir/Makefile" ] || rev=\$(sed -n 's/^PKGREVISION=[[:space:]]*//p' "\$dir/Makefile")
name=\$pkg-1.0\${rev:+nb\$rev}
work=$out/work/cat/\$pkg
[ "\$native" = no ] || work=$out/work-native/cat/\$pkg
case "\$target" in
    query)
        for v in \$queries; do
            case "\$v" in
                '\${WRKDIR}') echo "\$work" ;;
                '\${_COOKIE.tools}') echo "\$work/.tools_done" ;;
                '\${USE_TOOLS}') echo ;;
                *) exit 2 ;;
            esac
        done ;;
    show-var)
        case "\$varname" in
            EMBERBSD_NATIVE_TOOLSET_VERIFIED) echo fake ;;
            EMBERBSD_HOST_PYTHON) echo "$host_python" ;;
            EMBERBSD_SDK_SOURCE) echo "$out/sdk" ;;
            PACKAGES) echo "$out/packages" ;;
            PKG_INFO) if [ "\$native" = yes ]; then echo "$out/pkg_info -K $out/native-db"; else echo "$out/pkg_info -K $out/target-db"; fi ;;
            NATIVE_PKG_ADD_CMD) echo "$out/pkg_add" ;;
            *) echo ;;
        esac ;;
    show-vars)
        # The build-input digest (it reads CC) must not see ccache: the real
        # mk.conf adds the ccache chain to CC unless EMBERBSD_KEY_QUERY=yes.
        case " \$varnames " in
            *" CC "*) [ "\$key_query" = yes ] || { echo "input query without EMBERBSD_KEY_QUERY" >&2; exit 3; } ;;
        esac
        for v in \$varnames; do
            case "\$v" in
                NATIVE_PKG_ADD_CMD) echo "$out/pkg_add" ;;
                HOST_PKG_INFO) echo "$out/pkg_info -K $out/native-db" ;;
                _HOST_PKG_DBDIR) echo "$out/native-db" ;;
                _PKG_DBDIR) echo "$out/target-db" ;;
                PKG_INFO) if [ "\$native" = yes ]; then echo "$out/pkg_info -K $out/native-db"; else echo "$out/pkg_info -K $out/target-db"; fi ;;
                CROSSTARGETSETTINGS) echo ;;
                PACKAGES) echo "$out/packages" ;;
                OPSYS) echo NetBSD ;;
                MACHINE_ARCH) echo aarch64 ;;
                MACHINE_GNU_PLATFORM) echo aarch64--netbsd ;;
                EMBERBSD_HOST_PYTHON) echo "$host_python" ;;
                EMBERBSD_SDK_SOURCE) echo "$out/sdk" ;;
                PKGBASE) echo "\$pkg" ;;
                PKGNAME) echo "\$name" ;;
                PKGVERSION_NOREV) echo 1.0 ;;
                PKGPATH) echo "cat/\$pkg" ;;
                PKGFILE) if [ "\$native" = yes ]; then echo "$out/packages-native/All/\$name.tgz"; else echo "$out/packages/All/\$name.tgz"; fi ;;
                WRKDIR) echo "\$work" ;;
                WRKOBJDIR) echo "\${work%/cat/*}" ;;
                WRKSRC) echo "\$work/demo-1.0" ;;
                PATCHDIR) echo "\$dir/patches" ;;
                FILESDIR) echo "\$dir/files" ;;
                DISTINFO_FILE) echo "\$dir/distinfo" ;;
                CFLAGS) echo '-O2' ;;
                CONFIGURE_ENV)
                    if [ "\$fresh_makevars" = no ] && [ -f "\$work/.configure_makevars.mk" ]; then
                        echo FREETYPE_CONFIG=/usr/pkg/bin/freetype-config
                    else
                        echo FREETYPE_CONFIG=/bin/freetype-config
                    fi ;;
                _COOKIE.configure) echo "\$work/.configure_done" ;;
                GNU_CONFIGURE) echo no ;;
                CONFIGURE_DIRS) echo "\$work/demo-1.0" ;;
                CONFIG_SHELL) echo /bin/sh ;;
                .MAKE.MAKEFILES) echo "\$dir/Makefile ../../mk/bsd.pkg.mk $out/mk.conf" ;;
                .CURDIR) echo "\$dir" ;;
                *) echo ;;
            esac
        done ;;
    clean) echo "TARGET clean \$native" >> "$out/targets"; rm -rf "\$work" ;;
    depends-clean*|_package-clean) for t in \$target; do echo "TARGET \$t \$native" >> "$out/targets"; done ;;
    package-install|package|install)
        echo "TARGET \$target \$native stage=\$stage" >> "$out/targets"
        mkdir -p "\$work"
        if [ ! -f "\$work/.build_done" ]; then
            for c in extract configure; do echo "\$name" > "\$work/.\${c}_done"; done
            : > "\$work/.configure_makevars.mk"
            if [ ! -f "\$work/demo.o" ]; then
                echo "COMPILE \$name \$native" >> "$out/targets"
                echo "object of \$name" > "\$work/demo.o"
            fi
            if [ "\$native" = no ] && [ -f "$out/interrupt" ]; then exit 1; fi
            echo "\$name" > "\$work/.build_done"
        elif [ "\$(cat "\$work/.build_done")" != "\$name" ] && [ "\$stage" != yes ]; then
            echo "install-check-version refused \$name" >&2; exit 1
        fi
        echo "\$name" > "\$work/.install_done"
        echo "\$name" > "\$work/.package_done"
        if [ "\$native" = yes ]; then
            : > "$out/packages-native/All/\$name.tgz"; : > "$out/native-db/\$name"
        else
            : > "$out/packages/All/\$name.tgz"; : > "$out/target-db/\$name"
        fi ;;
    *) echo "unknown target: \$target" >&2; exit 2 ;;
esac
WRAP
chmod +x "$out/pkg_info" "$out/bmake"
printf '#!/bin/sh\nexit 0\n' > "$out/pkg_add"
chmod +x "$out/pkg_add"
fail() { echo "FAIL: $*" >&2; exit 1; }
target_work=$out/work/cat/demo
native_work=$out/work-native/cat/demo
bulk()
{
    env BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
        CROSS_BULK_SHELL="$selected_shell" CROSS_BULK_VARS_CACHE=no \
        CROSS_BULK_CPUS=2 CROSS_BULK_JOBS=1 \
        "$selected_shell" "$ports/scripts/cross-bulk.sh" build "$out/list" "$out/state" \
        > "$out/$1.log" 2>&1
}
revision() { sed "s/^PKGREVISION=.*/PKGREVISION=	$1/" "$out/tree/cat/demo/Makefile" > "$out/mk.tmp" && mv "$out/mk.tmp" "$out/tree/cat/demo/Makefile"; }
done_row() { awk -v p="$1" '$1 == p { n = $2 } END { print n }' "$out/state/done"; }
printf '%s\n' cat/demo cat/demo@native > "$out/list"
printf '%s\n' cat/demo cat/demo@native > "$out/state/order"
printf '%s\n' 'cat/demo cat/demo' 'cat/demo@native cat/demo@native' > "$out/state/edges"
: > "$out/state/done"

# A fresh compile is interrupted after configure and one target object.
# The retry sees pkgsrc's generated makevars and must resume that object.
: > "$out/targets"
: > "$out/interrupt"
if bulk interrupted; then fail 'expected the interrupted target to fail'; fi
[ -f "$target_work/demo.o" ] && [ -f "$target_work/.cross-bulk-start-inputs" ] ||
    fail 'interruption did not leave the object and starting inputs'
rm "$out/interrupt"
bulk first || fail "first build: $(cat "$out/first.log")"
[ "$(grep -c '^COMPILE demo-1.0nb1 no' "$out/targets")" -eq 1 ] || fail "retry did not keep the first target object: $(cat "$out/targets")"
[ "$(done_row cat/demo)" = demo-1.0nb1 ] || fail 'target nb1 was not recorded done'
# Both successful work directories were retired.
[ ! -e "$target_work" ] && [ ! -e "$native_work" ] || fail 'a successful build kept its work directory'

# Only PKGREVISION changes: no kept objects exist, so both roles compile again.
revision 2
: > "$out/targets"
bulk second || fail "revision build: $(cat "$out/second.log") $(cat "$out/state/logs/"*.log)"
[ "$(grep -c '^COMPILE demo-1.0nb2' "$out/targets")" -eq 2 ] || fail "revision change did not compile both roles: $(cat "$out/targets")"
! grep -q 'stage=yes' "$out/targets" || fail "an ordinary build used the stage-local path: $(cat "$out/targets")"
[ "$(done_row cat/demo)" = demo-1.0nb2 ] && [ "$(done_row cat/demo@native)" = demo-1.0nb2 ] || fail 'nb2 was not recorded done'
[ -f "$out/packages/All/demo-1.0nb2.tgz" ] || fail 'target nb2 package is missing'
[ ! -e "$target_work" ] && [ ! -e "$native_work" ] || fail 'the revision build kept its work directory'

# Explicit stage-local recovery: package-install, or patch-refresh with a
# stub for the stage patch transaction in a copy of the scripts.
mkdir -p "$out/ports"
cp -R "$ports/scripts" "$out/ports/scripts"
printf '%s\n' 'print("stub patch refresh")' > "$out/ports/scripts/stage-local-patch-refresh.py"
recover()
{
    rlog=$1 rmode=$2
    shift 2
    for node do
        env BMAKE="$out/bmake" MAKECONF="$out/mk.conf" PKGSRCDIR="$out/tree" \
            CROSS_BULK_TEST_HOST_PYTHON="$host_python" CROSS_BULK_TEST_SDK_SOURCE="$out/sdk" \
            CROSS_BULK_VARS_CACHE=no CROSS_BULK_TEST_CPUS=2 \
            "$selected_shell" "$out/ports/scripts/cross-bulk.sh" "$rmode" "$node" "$out/state" \
            >> "$out/$rlog.log" 2>&1 || fail "$rmode of $node: $(cat "$out/$rlog.log") $(cat "$out/state/logs/"*.log)"
    done
}
no_records()
{
    [ ! -e "$target_work/.cross-bulk-inputs" ] || fail "$1 left a build-input record in $target_work"
}
stops()
{
    : > "$out/targets"
    rc=0
    bulk "$1" || rc=$?
    [ "$rc" -ne 0 ] || fail "$1: a revision-only change after recovery did not stop: $(cat "$out/targets")"
    grep -q 'no recorded build inputs for this work directory' "$out/state/logs/"*worker.log ||
        fail "$1: the refusal is unclear: $(cat "$out/state/logs/"*worker.log)"
    ! grep -Eq '^TARGET .* no( |$)' "$out/targets" || fail "$1: stale objects were repackaged: $(cat "$out/targets")"
}

# An interrupted target build keeps its work directory (the native role
# completes and is retired). A revision change then preserves the objects and
# stops: only the starting inputs are recorded.
revision 3
: > "$out/targets"
: > "$out/interrupt"
if bulk interrupted-again; then fail 'expected the interrupted target to fail'; fi
rm "$out/interrupt"
[ "$(cat "$target_work/demo.o")" = 'object of demo-1.0nb3' ] || fail 'interruption did not keep the target objects'
revision 4
stops after-interruption
[ "$(cat "$target_work/demo.o")" = 'object of demo-1.0nb3' ] || fail 'the refusal touched the target objects'

# A package-install recovery repackages the kept objects: it writes no record,
# so the next revision change stops again.
: > "$out/targets"
recover recovery package-install cat/demo
! grep -q '^COMPILE' "$out/targets" || fail 'package-install recovery compiled'
grep -q '^TARGET package-install no stage=yes$' "$out/targets" || fail "recovery did not use the stage-local path: $(cat "$out/targets")"
no_records 'package-install'
revision 5
stops after-recovery

# patch-refresh and package-install do not compile every object from the
# current inputs: no record afterwards, and the next revision change stops.
printf '%s\n' '+refreshed' >> "$out/tree/cat/demo/patches/patch-demo.c"
: > "$out/targets"
recover refresh patch-refresh cat/demo
no_records 'patch-refresh'
recover refresh-install package-install cat/demo
! grep -q '^COMPILE' "$out/targets" || fail 'package-install after patch-refresh compiled'
no_records 'package-install after patch-refresh'
revision 6
stops after-refresh-recovery

# Removing the kept directory is an explicit decision: the next build
# compiles the target again and retires its work directory.
rm -rf "$target_work"
: > "$out/targets"
bulk clean || fail "clean build: $(cat "$out/clean.log")"
[ "$(grep -c '^COMPILE demo-1.0nb6 no' "$out/targets")" -eq 1 ] || fail "clean build did not compile the target: $(cat "$out/targets")"
[ ! -e "$target_work" ] || fail 'the clean build kept its work directory'

echo 'PASS: successful work directories are retired and a revision change compiles again; kept failed directories resume, stop on a revision change, and stage-local recovery writes no record'
