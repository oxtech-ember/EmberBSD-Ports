#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Validate source metadata before creating a pkgsrc export.
set -eu
profile=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
recipes=$(CDPATH= cd -- "$profile/../../pkgsrc" && pwd -P)
pkg=$recipes/multimedia/ffmpeg9
expected='multimedia/ffmpeg9 ffmpeg-9.1.tar.xz 1a4d394ae63d190a526cd052eb4415c156b5c5e2df37efab41a7de0b8fde2433 https://ffmpeg.org/releases/ffmpeg-9.1.tar.xz'
actual=$(awk '$1=="multimedia/ffmpeg9" { if (NF != 4) exit 1; print $1, $2, $3, $4 }' "$profile/sources.tsv")
[ "$actual" = "$expected" ] || { echo 'Incorrect common media source pin.' >&2; exit 2; }
for file in Makefile Makefile.common DESCR ALTERNATIVES PLIST distinfo options.mk buildlink3.mk patches/patch-zz-rtp-clock-state patches/patch-zz-rtp-open-cleanup patches/patch-zz-sdp-range-bounds patches/patch-zz-v4l2-native-m2m patches/patch-zz-v4l2-output-layout patches/patch-zz-v4l2-output-request; do
    [ -f "$pkg/$file" ] || { echo "Incomplete FFmpeg recipe: $file" >&2; exit 2; }
done
required=$(awk '/^SHA1 \(patch-/ {gsub(/[()]/,"",$2); print $2}' "$pkg/distinfo")
[ "$(printf '%s\n' "$required" | wc -l | tr -d ' ')" = 26 ] || {
    echo 'Incomplete FFmpeg patch manifest.' >&2; exit 2;
}
[ "$(find "$pkg/patches" -type f -name 'patch-*' | wc -l | tr -d ' ')" = 26 ] || {
    echo 'FFmpeg patch inventory differs.' >&2; exit 2;
}
for name in $required; do
    expected=$(awk -v n="($name)" '$1=="SHA1" && $2==n {print $4}' "$pkg/distinfo")
    actual=$(sed '/[$]NetBSD.*/d' "$pkg/patches/$name" | shasum -a 1 | awk '{print $1}')
    [ "$actual" = "$expected" ] || { echo "FFmpeg patch checksum differs: $name" >&2; exit 2; }
done

# LAME is an MP3 dependency of the same FFmpeg provider, not a reduced probe.
expected='audio/lame lame-4.0.tar.gz 3df5124d5ad3a98312ffd7ba6a9b36230e4f8a3e66d3ce0f425e336c32d216eb https://downloads.sourceforge.net/project/lame/lame/4.0/lame-4.0.tar.gz'
actual=$(awk '$1=="audio/lame" { if (NF != 4) exit 1; print $1, $2, $3, $4 }' "$profile/sources.tsv")
[ "$actual" = "$expected" ] || { echo 'Incorrect LAME source pin.' >&2; exit 2; }
pkg=$recipes/audio/lame
for file in Makefile DESCR PLIST distinfo options.mk buildlink3.mk patches/patch-zz-frontend-encoding; do
    [ -f "$pkg/$file" ] || { echo "Incomplete LAME recipe: $file" >&2; exit 2; }
done
[ "$(awk '/^SHA1 \(patch-/ {n++} END {print n}' "$pkg/distinfo")" = 4 ] || {
    echo 'Incomplete LAME patch manifest.' >&2; exit 2;
}
[ "$(find "$pkg/patches" -type f -name 'patch-*' | wc -l | tr -d ' ')" = 4 ] || {
    echo 'LAME patch inventory differs.' >&2; exit 2;
}

expected='multimedia/x265 x265_4.4.tar.gz b33b181351b004994cc02a92b4d24f389c2d666caf5edb8a96a43422e0989aee https://github.com/Multicorewareinc/x265/releases/download/4.4/x265_4.4.tar.gz'
actual=$(awk '$1=="multimedia/x265" { if (NF != 4) exit 1; print $1, $2, $3, $4 }' "$profile/sources.tsv")
[ "$actual" = "$expected" ] || { echo 'Incorrect x265 source pin.' >&2; exit 2; }
pkg=$recipes/multimedia/x265
for file in Makefile DESCR PLIST distinfo options.mk buildlink3.mk; do
    [ -f "$pkg/$file" ] || { echo "Incomplete x265 recipe: $file" >&2; exit 2; }
done
[ "$(awk '/^SHA1 \(patch-/ {n++} END {print n}' "$pkg/distinfo")" = 5 ] || {
    echo 'Incomplete x265 patch manifest.' >&2; exit 2;
}
[ "$(find "$pkg/patches" -type f -name 'patch-*' | wc -l | tr -d ' ')" = 5 ] || {
    echo 'x265 patch inventory differs.' >&2; exit 2;
}

expected="multimedia/libaom libaom-3.15.3.tar.gz 12c01dc731ed7b5a999e28120b45bf58a002ba3435a4ba2cfbc1e084a27c9c04 https://storage.googleapis.com/aom-releases/libaom-3.15.3.tar.gz"
actual=$(awk '$1=="multimedia/libaom" { if (NF != 4) exit 1; print $1, $2, $3, $4 }' "$profile/sources.tsv")
[ "$actual" = "$expected" ] || { echo "Incorrect libaom source pin." >&2; exit 2; }

expected='audio/pulseaudio pulseaudio-17.0.tar.xz 053794d6671a3e397d849e478a80b82a63cb9d8ca296bd35b73317bb5ceb87b5 https://freedesktop.org/software/pulseaudio/releases/pulseaudio-17.0.tar.xz'
actual=$(awk '$1=="audio/pulseaudio" { if (NF != 4) exit 1; print $1, $2, $3, $4 }' "$profile/sources.tsv")
[ "$actual" = "$expected" ] || { echo 'Incorrect PulseAudio source pin.' >&2; exit 2; }

expected='multimedia/libvpx libvpx-1.17.0.tar.gz 1020f184046187baa2985dbde38e0691f49c44088bca7a1842b0236c6081dc0a https://github.com/webmproject/libvpx/archive/v1.17.0.tar.gz'
actual=$(awk '$1=="multimedia/libvpx" { if (NF != 4) exit 1; print $1, $2, $3, $4 }' "$profile/sources.tsv")
[ "$actual" = "$expected" ] || { echo 'Incorrect libvpx source pin.' >&2; exit 2; }

expected='devel/libdaemon libdaemon-0.14.tar.gz fd23eb5f6f986dcc7e708307355ba3289abe03cc381fc47a80bca4a50aa6b834 https://0pointer.de/lennart/projects/libdaemon/libdaemon-0.14.tar.gz'
actual=$(awk '$1=="devel/libdaemon" { if (NF != 4) exit 1; print $1, $2, $3, $4 }' "$profile/sources.tsv")
[ "$actual" = "$expected" ] || { echo 'Incorrect libdaemon source pin.' >&2; exit 2; }

expected='databases/tdb tdb-1.4.16.tar.gz 2e0482c4c8578f0b740bff6b849dbe8a0c79e601edbf4f8fe25f2bee58b98ec8 https://www.samba.org/ftp/tdb/tdb-1.4.16.tar.gz'
actual=$(awk '$1=="databases/tdb" { if (NF != 4) exit 1; print $1, $2, $3, $4 }' "$profile/sources.tsv")
[ "$actual" = "$expected" ] || { echo 'Incorrect TDB source pin.' >&2; exit 2; }

# All source entries own complete recipes and every source patch is checksummed.
awk -F '\t' '!/^#/ && NF { if (NF != 4 || $1 !~ /^[a-z0-9][a-z0-9-]*\/[a-z0-9][a-z0-9+-]*$/ || $2 !~ /^[a-zA-Z0-9][a-zA-Z0-9._+-]*\.tar\.(xz|gz)$/ || $4 !~ /^https:\/\// || seen[$1]++ || length($3) != 64 || $3 !~ /^[0-9a-f]+$/) exit 1; count++ } END { if (count != 22) exit 1 }' "$profile/sources.tsv"
while IFS="$(printf '\t')" read -r recipe archive sha url; do
    case "$recipe" in ''|'#'*) continue ;; esac
    pkg=$recipes/$recipe
    case "$recipe" in
        multimedia/ffmpeg9|audio/lame|multimedia/x265|multimedia/libaom|audio/pulseaudio|multimedia/libvpx|devel/libdaemon|databases/tdb|audio/sonic|audio/espeak-ng|audio/speech-dispatcher|audio/flite|textproc/libxml2) ;;
        *)
            case "$archive" in *-1.28.10.tar.xz) ;; *) echo "Wrong GStreamer family version: $recipe" >&2; exit 2 ;; esac
            [ "$(awk '$1 == "GST_VERSION=" {print $2}' "$recipes/multimedia/gstreamer1/version.mk")" = 1.28.10 ] || exit 2
            ;;
    esac
    for algorithm in BLAKE2s SHA512 Size; do
        awk -v a="$algorithm" -v n="($archive)" '$1==a && $2==n {found=1} END {exit !found}' "$pkg/distinfo" || {
            echo "Missing source digest: $recipe/$archive/$algorithm" >&2; exit 2;
        }
    done
    for file in Makefile PLIST distinfo; do
        [ -f "$pkg/$file" ] || { echo "Incomplete media recipe: $recipe/$file" >&2; exit 2; }
    done
    for name in $(awk '/^SHA1 \(patch-/ {gsub(/[()]/,"",$2); print $2}' "$pkg/distinfo"); do
        expected=$(awk -v n="($name)" '$1=="SHA1" && $2==n {print $4}' "$pkg/distinfo")
        actual=$(sed '/[$]NetBSD.*/d' "$pkg/patches/$name" | shasum -a 1 | awk '{print $1}')
        [ "$actual" = "$expected" ] || { echo "Media patch checksum differs: $recipe/$name" >&2; exit 2; }
    done
done < "$profile/sources.tsv"
