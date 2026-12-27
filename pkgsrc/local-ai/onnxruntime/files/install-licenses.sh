#!/bin/sh
# SPDX-License-Identifier: MIT
set -eu
source=$1 deps=$2 prefix=$3 recipe=$4
licenses=$prefix/share/licenses/onnxruntime
mkdir -p "$licenses" "$prefix/share/doc/onnxruntime"
cp "$source/LICENSE" "$source/ThirdPartyNotices.txt" "$licenses/"
cp "$recipe/files/SOURCE" "$prefix/share/doc/onnxruntime/"
for name in eigen5 mp11 date gsl safeint onnx re2 flatbuffers nlohmann_json; do
    mkdir -p "$licenses/$name"
done
cp "$recipe/licenses/eigen5/"* "$licenses/eigen5/"
cp "$recipe/licenses/BSL-1.0.txt" "$licenses/mp11/LICENSE_1_0.txt"
cp "$deps/include/boost/mp11.hpp" "$licenses/mp11/copyright-notice.hpp"
cp "$deps/share/licenses/howardhinnant-date/LICENSE.txt" "$licenses/date/"
cp "$deps/share/licenses/microsoft-gsl/LICENSE" "$licenses/gsl/"
cp "$deps/share/licenses/safeint/LICENSE" "$licenses/safeint/"
cp "$deps/share/licenses/onnx/LICENSE" "$deps/share/licenses/onnx/NOTICE" "$licenses/onnx/"
cp "$recipe/licenses/re2/LICENSE" "$licenses/re2/"
cp "$recipe/licenses/flatbuffers/LICENSE" "$licenses/flatbuffers/"
cp "$recipe/licenses/LICENSE.MIT" "$licenses/nlohmann_json/"
