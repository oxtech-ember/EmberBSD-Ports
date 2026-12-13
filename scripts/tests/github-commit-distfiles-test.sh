#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Regression fixture for DIST_SUBDIR checks.
# Usage: github-commit-distfiles-test.sh NEW_WORK
set -eu
[ "$#" -eq 1 ] || { echo "Usage: $0 NEW_WORK" >&2; exit 2; }
work=$1
case "$work" in /*) ;; *) echo 'NEW_WORK must be absolute' >&2; exit 2 ;; esac
[ ! -e "$work" ] || { echo "NEW_WORK already exists: $work" >&2; exit 2; }
root=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
checker=$root/scripts/tests/github-commit-distfiles.sh
tree=$work/pkgsrc
mkdir -p "$tree/lang/good" "$tree/lang/wrong" "$tree/lang/literal"

cat > "$tree/lang/good/Makefile" <<'EOF'
DISTNAME=sample-1.0
GITHUB_TAG=0123456789abcdef0123456789abcdef01234567
DIST_SUBDIR=vendor/sample
EOF
printf '%s\n' '$NetBSD$' \
    '(vendor/sample/sample-1.0-0123456789abcdef0123456789abcdef01234567.tar.gz) = checksum' \
    > "$tree/lang/good/distinfo"

cat > "$tree/lang/wrong/Makefile" <<'EOF'
DISTNAME=wrong-1.0
GITHUB_TAG=0123456789abcdef0123456789abcdef01234568
DIST_SUBDIR=vendor/wrong
EOF
printf '%s\n' '$NetBSD$' \
    '(other/wrong-1.0-0123456789abcdef0123456789abcdef01234568.tar.gz) = checksum' \
    > "$tree/lang/wrong/distinfo"

cat > "$tree/lang/literal/Makefile" <<'EOF'
DISTNAME=literal-1.0
GITHUB_TAG=0123456789abcdef0123456789abcdef01234569
EOF
printf '%s\n' '$NetBSD$' \
    '(elsewhere/literal-1.0-0123456789abcdef0123456789abcdef01234569.tar.gz) = checksum' \
    > "$tree/lang/literal/distinfo"

if sh "$checker" "$tree" > "$work/good.log" 2>&1; then
    echo 'FAIL: accepted a wrong or missing DIST_SUBDIR path' >&2
    exit 1
fi
grep -Fq 'distinfo has no entry for vendor/wrong/wrong-1.0-0123456789abcdef0123456789abcdef01234568.tar.gz' \
    "$work/good.log" || { cat "$work/good.log" >&2; exit 1; }
grep -Fq 'distinfo has no entry for literal-1.0-0123456789abcdef0123456789abcdef01234569.tar.gz' \
    "$work/good.log" || { cat "$work/good.log" >&2; exit 1; }
! grep -Fq 'lang/good/distinfo has no entry' "$work/good.log" || {
    cat "$work/good.log" >&2
    exit 1
}

sed 's#vendor/sample/#wrong/#' "$tree/lang/good/distinfo" > "$tree/lang/good/distinfo.tmp"
mv "$tree/lang/good/distinfo.tmp" "$tree/lang/good/distinfo"
if sh "$checker" "$tree" > "$work/wrong.log" 2>&1; then
    echo 'FAIL: accepted a distinfo path outside DIST_SUBDIR' >&2
    exit 1
fi
grep -Fq 'distinfo has no entry for vendor/sample/sample-1.0-0123456789abcdef0123456789abcdef01234567.tar.gz' \
    "$work/wrong.log" || { cat "$work/wrong.log" >&2; exit 1; }

mkdir "$tree/lang/dynamic"
cat > "$tree/lang/dynamic/Makefile" <<'EOF'
DISTNAME=dynamic-1.0
GITHUB_TAG=0123456789abcdef0123456789abcdef01234570
DIST_SUBDIR=${PKGBASE}
EOF
printf '%s\n' '$NetBSD$' > "$tree/lang/dynamic/distinfo"
if sh "$checker" "$tree" > "$work/dynamic.log" 2>&1; then
    echo 'FAIL: silently accepted an unresolved DIST_SUBDIR' >&2
    exit 1
fi
grep -Fq 'has an unresolved DIST_SUBDIR: ${PKGBASE}' "$work/dynamic.log" || {
    cat "$work/dynamic.log" >&2
    exit 1
}

echo 'PASS: DIST_SUBDIR prefixes, bare paths, wrong paths, and unresolved variables'
