#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted), installed upstream lit package acceptance.
set -eu
[ "$#" = 3 ] || { echo "Usage: $0 UPSTREAM_LIT_TESTS NEW_OUTPUT SELECTION" >&2; exit 2; }
[ "$(uname -s)" = NetBSD ] || exit 2
tests=$1 work=$2 selection=$3
for path do
    case "$path" in /*) ;; *) exit 2;; esac
    case "$path" in *[!a-zA-Z0-9_./-]*) exit 2;; esac
done
export PATH=/usr/pkg/gcc16/bin:/usr/pkg/bin:/usr/pkg/sbin:/bin:/usr/bin:/sbin:/usr/sbin
unset PYTHONHOME PYTHONPATH LD_LIBRARY_PATH LD_PRELOAD
recipe=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
pkgname=$(sh "$recipe/graph-package-name.sh" "$selection" devel/py-llvm-lit)
mkdir "$work"
pkg_info -e "$pkgname"
pkg_admin check "$pkgname" > "$work/package-integrity.txt"
release=${pkgname##*-}
release=${release%nb*}
python=${pkgname%%-*}
case "$python" in py3[0-9]*) python=python3.${python#py3} ;; *) exit 2 ;; esac
metadata=/usr/pkg/lib/$python/site-packages/lit-$release.dev0.dist-info
grep -Fx "Version: $release.dev0" "$metadata/METADATA"
grep -Fx 'Root-Is-Purelib: true' "$metadata/WHEEL"
grep -Fx 'Tag: py3-none-any' "$metadata/WHEEL"
test -s "$metadata/licenses/LICENSE.TXT"
for command in lit llvm-lit; do
    head -1 "/usr/pkg/bin/$command" | grep -Fx "#!/usr/pkg/bin/$python"
    "$command" --version | tee "$work/$command-version.txt"
    grep -Fq "${release}dev" "$work/$command-version.txt"
done
mkdir "$work/suite"
# Use the upstream configuration unchanged; no local Python implementation.
cp "$tests/Inputs/shtest-shell/lit.cfg" "$work/suite/lit.cfg"
printf '# RUN: true\n' > "$work/suite/pass.txt"
printf '# RUN: false\n' > "$work/suite/fail.txt"
printf '# XFAIL: *\n# RUN: false\n' > "$work/suite/expected.txt"
cd "$work"
llvm-lit -v suite/pass.txt suite/expected.txt > pass.txt 2>&1
grep -q 'PASS:' pass.txt
grep -q 'XFAIL:' pass.txt
if llvm-lit -v suite/fail.txt > fail.txt 2>&1; then
    echo 'Failed test incorrectly returned success.' >&2; exit 1
else
    test "$?" = 1
fi
grep -q 'FAIL:' fail.txt
echo 'PASS: installed wheel metadata, launcher, module, passing/expected/failed shell tests.'
