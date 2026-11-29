#!/bin/sh
# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). OpenCV 5.1.0 DNN with the external protobuf.
# Usage: opencv-dnn-protobuf.sh [WRKSRC]
# OpenCV 5.1.0 already removes the obsolete Caffe and TensorFlow readers from
# OpenCV 5.0.0. Without arguments, check the recipe carries no stale backport
# or cleanup hook. With WRKSRC, check the release sources used by the package.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
g=$here/../../../pkgsrc/graphics/opencv
fail=0
patch=patch-modules_dnn_protobuf__io
[ ! -f "$g/patches/$patch" ] ||
    { echo "FAIL: graphics/opencv keeps obsolete $patch"; fail=1; }
if grep -q 'modules/dnn/src/caffe\|modules/dnn/misc/caffe\|protobuf_io' "$g/Makefile.common"; then
    echo 'FAIL: Makefile.common still handles the removed Caffe backport'; fail=1
fi
grep -q '^PATCHDIR=.*graphics/opencv/patches' "$g/../opencv-contrib/Makefile" ||
    { echo "FAIL: graphics/opencv-contrib does not use the opencv patches"; fail=1; }
if [ "$#" = 1 ]; then
    dnn=$1/modules/dnn
    [ -d "$dnn" ] || { echo "Usage: $0 [WRKSRC]" >&2; exit 2; }
    for d in src/caffe misc/caffe src/tensorflow; do
        [ ! -e "$dnn/$d" ] || { echo "FAIL: obsolete $d is still in $dnn"; fail=1; }
    done
    if find "$dnn/src" "$dnn/CMakeLists.txt" -type f ! -name '*.orig' -exec \
        grep -lE 'opencv-caffe\.pb\.h|caffe/caffe_io\.hpp|caffe/glog_emulator\.hpp|misc/caffe|src/tensorflow' {} + |
        grep .; then
        echo 'FAIL: DNN sources still refer to removed readers'; fail=1
    fi
    grep -q 'src/onnx/opencv-onnx.proto' "$dnn/CMakeLists.txt" ||
        { echo 'FAIL: the ONNX protobuf source is missing'; fail=1; }
    grep -q 'onnx_dtype_convert.hpp' "$dnn/src/layers/cast2_layer.cpp" ||
        { echo 'FAIL: ONNX dtype conversion is missing'; fail=1; }
elif [ "$#" != 0 ]; then
    echo "Usage: $0 [WRKSRC]" >&2; exit 2
fi
[ "$fail" = 0 ] && echo 'PASS: OpenCV 5.1 DNN uses the upstream protobuf and ONNX sources'
exit "$fail"
