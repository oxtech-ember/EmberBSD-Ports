#!/bin/sh
# Origin: EmberBSD (AI-assisted).
# Run with the installed converter and PHP CLI in a writable directory.
set -eu
work=$(mktemp -d ./calltree.XXXXXXXX)
trap 'rm -r "$work"' EXIT
(
    cd "$work"
    pprof2calltree --help | grep -F 'pprof2calltree -f'
    if pprof2calltree -f missing 2>/dev/null; then exit 1; fi
    printf 'invalid\n' > bad
    if pprof2calltree -f bad 2>/dev/null; then exit 1; fi
    test ! -f cachegrind.out.bad
    cat >pprof.42.1 <<'EOF'
APD profiling
END_HEADER
! 1 /tmp/ember.php
& 1 main 2
& 2 render 2
+ 1 1 1
@ 0 0 5
+ 2 1 7
@ 1 9 0 0 12
- 2
+ 2 1 8
@ 1 9 0 0 13
- 2
- 1
EOF
    pprof2calltree -f pprof.42.1
    out=cachegrind.out.pprof.42.1
    grep -qx 'summary: 30' "$out"
    grep -qx 'fn=render' "$out"
    grep -qx '9 25' "$out"
    grep -qx '1 5' "$out"
    grep -qx '7 12' "$out"
    grep -qx '8 13' "$out"
    test "$(grep -cx 'cfn=render' "$out")" -eq 2
    test "$(grep -cx 'calls=1 0' "$out")" -eq 2
    if [ "$#" -gt 0 ]; then "$@" "$out"; fi
)
echo RESULT-PPROF-PASS
