#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Usage: netbsd-condattr.sh TARGET_CXX LLVM_NM BOOST_INCLUDE [INCLUDE ...]
# Use the target compiler command and the patched or installed Boost headers.
set -eu
[ "$#" -ge 3 ] || exit 2
cxx=$1
nm=$2
shift 2
work=$(mktemp -d "${TMPDIR:-/tmp}/boost-condattr.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
for inc in "$@"; do
	shift
	set -- "$@" "-I$inc"
done
"$cxx" -std=c++17 "$@" -c -x c++ -o "$work/test.o" - <<'CPP'
#include <pthread.h>
#if defined(pthread_condattr_init)
#define EXPECT_CONDATTR_MACRO
#endif
#include <boost/asio/detail/posix_event.hpp>
#include <boost/thread/condition_variable.hpp>
#include <boost/interprocess/sync/interprocess_condition.hpp>

#if defined(EXPECT_CONDATTR_MACRO) && !defined(pthread_condattr_init)
#error "Boost changed a NetBSD header macro"
#endif

void test_conditions() {
  boost::asio::detail::posix_event event;
  boost::condition_variable local;
  boost::interprocess::interprocess_condition shared;
}
CPP
"$nm" --undefined-only "$work/test.o" >"$work/imports"
if grep '__libc_condattr_' "$work/imports"; then
	echo 'The object imports private symbols absent from NetBSD 11.1.' >&2
	exit 1
fi
for attr in init setclock destroy; do
	grep -q "[[:space:]]pthread_condattr_${attr}$" "$work/imports" || exit 1
done
