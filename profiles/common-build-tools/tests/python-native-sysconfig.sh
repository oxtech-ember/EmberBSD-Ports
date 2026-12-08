#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted), native NetBSD sysconfig publication.
#
# Usage: BMAKE='bmake -m SYS_MK_DIR' [AWK=nawk] python-native-sysconfig.sh \
#     PKGSRC NATIVE_MAKECONF CROSS_MAKECONF NEW_WORK [NATIVE_NETBSD_ARGS...]
#
# A native build of lang/python315 on NetBSD used to install the sysconfig it
# generated: seed or compiler names such as <dir>/x86_64--netbsd-gcc and the
# build-tree tool wrappers. Only Darwin native and cross builds had a rewrite.
# Check, with real pkgsrc metadata, that native NetBSD publishes plain tool
# names, that Darwin native and cross keep their own rewrite, and run the
# rewrite filter on a native NetBSD sysconfig fixture.
#
# NATIVE_NETBSD_ARGS select a native NetBSD query on a host that is not
# NetBSD, for example USE_CROSS_COMPILE=no OPSYS=NetBSD MACHINE_ARCH=x86_64
# OS_VERSION=11.0 MACHINE_GNU_PLATFORM=x86_64--netbsd. On NetBSD, pass none.
# NATIVE_MAKECONF must not select a cross build. Nothing is built.
set -eu
[ "$#" -ge 4 ] || {
	echo "Usage: $0 PKGSRC NATIVE_MAKECONF CROSS_MAKECONF NEW_WORK [NATIVE_NETBSD_ARGS...]" >&2
	exit 2
}
pkgsrc=$1 nativeconf=$2 crossconf=$3 work=$4
shift 4
bmake=${BMAKE:-bmake}
awk=${AWK:-awk}
mkdir "$work"
recipe=$pkgsrc/lang/python315
fail() { echo "FAIL: $*" >&2; exit 1; }

query() { # MAKECONF VARIABLE ARGS...
	conf=$1 var=$2
	shift 2
	$bmake -C "$recipe" MAKECONF="$conf" WRKOBJDIR="$work/objects" "$@" \
		-V "\${$var}" 2> "$work/query.err" || {
		cat "$work/query.err" >&2
		fail "bmake query of $var"
	}
}

# Native NetBSD: the rewrite is selected and knows the machine triplet.
classes=$(query "$nativeconf" SUBST_CLASSES "$@")
for class in native-sysconfig native-config-make; do
	case " $classes " in
	*" $class "*) ;;
	*) fail "native NetBSD has no $class (SUBST_CLASSES: $classes)" ;;
	esac
done
for class in native-sysconfig native-config-make; do
	filter=$(query "$nativeconf" "SUBST_FILTER_CMD.$class" "$@")
	case $filter in
	*native-paths.awk*) ;;
	*) fail "$class does not use native-paths.awk: $filter" ;;
	esac
	case $filter in
	*" -v triplet="*) ;;
	*) fail "$class gives native NetBSD no machine triplet: $filter" ;;
	esac
done
native_name=$(query "$nativeconf" PKGNAME "$@")
echo "PASS: native NetBSD ($native_name) rewrites sysconfig and config Makefile"

# The installed payload changes: the revision must differ from the cross ones.
cross_name=$(query "$crossconf" PKGNAME)
[ "$native_name" != "$cross_name" ] ||
	fail "native NetBSD and cross builds publish the same package name $cross_name"
echo "PASS: native NetBSD $native_name differs from cross $cross_name"

# Cross keeps its own rewrite and gains no native one.
cross_classes=$(query "$crossconf" SUBST_CLASSES)
for class in target-sysconfig target-makefile; do
	case " $cross_classes " in
	*" $class "*) ;;
	*) fail "cross lost $class: $cross_classes" ;;
	esac
done
case " $cross_classes " in
*" native-sysconfig "*) fail "cross selected the native rewrite: $cross_classes" ;;
esac
echo "PASS: cross keeps target-sysconfig and target-makefile only"

# Rewrite filter on a native NetBSD sysconfig and Makefile.
filter=$recipe/files/native-paths.awk
w=/build/pkgsrc/lang/python315/work
cat > "$work/input" <<DATA
'AR': '/usr/pkg/gcc16/bin/x86_64--netbsd-ar',
'CC': '/usr/pkg/gcc16/bin/x86_64--netbsd-gcc -D_GNU_SOURCE',
'CXX': '/seed/bin/x86_64--netbsd-g++ -std=c++20',
'LDSHARED': '/seed/bin/x86_64--netbsd-gcc -shared -L$w/.buildlink/lib',
'RANLIB': 'x86_64--netbsd-ranlib',
'CPP': '$w/.cwrapper/bin/x86_64--netbsd-gcc-16.2.0 -E',
'MKDIR_P': '$w/.tools/bin/gmkdir -p',
'INSTALL': '$w/.tools/bin/bsdinstall -c -o root -g wheel',
'HOST_GNU_TYPE': 'x86_64--netbsd',
'LIBGCC': '-L/usr/lib/gcc/x86_64--netbsd/16 -lgcc',
'OTHER': '/opt/bin/x86_64--netbsd-config /opt/x86_64--netbsd-gccx',
CC=		/seed/bin/x86_64--netbsd-gcc
AR=		/seed/bin/x86_64--netbsd-ar rc
DATA
cat > "$work/expected" <<'DATA'
'AR': 'ar',
'CC': 'gcc -D_GNU_SOURCE',
'CXX': 'g++ -std=c++20',
'LDSHARED': 'gcc -shared -L/usr/pkg/lib',
'RANLIB': 'ranlib',
'CPP': 'gcc-16.2.0 -E',
'MKDIR_P': 'gmkdir -p',
'INSTALL': 'bsdinstall -c',
'HOST_GNU_TYPE': 'x86_64--netbsd',
'LIBGCC': '-L/usr/lib/gcc/x86_64--netbsd/16 -lgcc',
'OTHER': '/opt/bin/x86_64--netbsd-config /opt/x86_64--netbsd-gccx',
CC=		gcc
AR=		ar rc
DATA
run_filter() { # INPUT [AWK ARGS...]
	input=$1
	shift
	$awk -v work=$w -v source=$w/Python-3.15.2 -v ports=/build/pkgsrc \
		-v prefix=/usr/pkg -v owner=root -v group=wheel "$@" \
		-f "$filter" "$input"
}
run_filter "$work/input" -v triplet=x86_64--netbsd > "$work/actual"
cmp "$work/expected" "$work/actual" || {
	diff "$work/expected" "$work/actual" >&2 || :
	fail "native NetBSD filter output"
}
echo "PASS: native NetBSD tool names, wrapper and build-tree paths are rewritten"

# Without a triplet (native Darwin) tool names stay as they are.
run_filter "$work/input" > "$work/plain"
grep -q "^CC=	*/seed/bin/x86_64--netbsd-gcc\$" "$work/plain" ||
	fail "filter without a triplet rewrote a tool name"
echo "PASS: filter without a triplet keeps tool names"

# A foreign or malformed triplet is refused, not guessed.
for bad in x86_64 x86_64-- 'x86_64--net bsd'; do
	if run_filter "$work/input" -v "triplet=$bad" > "$work/bad" 2>/dev/null; then
		fail "malformed triplet '$bad' accepted"
	fi
done
echo "PASS: malformed triplets are refused"
echo "PASS: python315 native sysconfig publication"
