#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Query the final pkgsrc variables after the platform rules run.
set -eu
[ "$#" -eq 2 ] || { echo "Usage: $0 PKGSRC MAKECONF" >&2; exit 2; }
: "${BMAKE:?Set BMAKE to the SDK bmake}"
recipe=$1/audio/fluidsynth
conf=$2
query() { "$BMAKE" -C "$recipe" MAKECONF="$conf" "$@"; }
fail() { echo "FAIL: $*" >&2; exit 1; }

[ "$(query -V '${OPSYS}:${USE_CROSS_COMPILE}')" = NetBSD:yes ] ||
    fail 'select an EmberBSD cross profile'
transform='${BUILDLINK_TRANSFORM:M*incompatible-pointer-types*}'
[ -z "$(query -V "$transform")" ] ||
    fail 'the target must keep the incompatible pointer type check'
# Evaluate SunOS metadata only. The cross profile builds EmberBSD.
[ "$(query OPSYS=SunOS -V "$transform")" = 'rm:-Werror=incompatible-pointer-types' ] ||
    fail 'the SunOS mlock workaround must apply only to SunOS'
[ "$(query -V '${PTHREAD_AUTO_VARS}')" = yes ] ||
    fail 'the C++11 thread check needs the pthread flags'
case $(query -V '${PKG_SUPPORTED_OPTIONS} ${CMAKE_CONFIGURE_ARGS}') in
    *sdl2*) fail 'FluidSynth supports only the SDL3 backend for SDL' ;;
esac
echo 'PASS: FluidSynth compiler flags and audio options'
