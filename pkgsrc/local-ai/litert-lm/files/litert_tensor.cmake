# SPDX-License-Identifier: Apache-2.0
# Adapted from LiteRT tensor/CMakeLists.txt.
# Build only the official LiteRT Tensor API libraries used by the LM CPU path.
# The official tensor CMakeLists also adds examples with external downloads.
set(_tensor "${EMBER_LITERT_SOURCE_DIR}/tensor")

add_library(litert_tensor_api_utils STATIC "${_tensor}/utils/parallel.cc")
target_include_directories(litert_tensor_api_utils PUBLIC
  "${_lm_generated}" "${EMBER_LITERT_SOURCE_DIR}"
  "${EMBER_LITERT_PREFIX}/include" "${_tensor}" "${TFLITE_SOURCE_DIR}")
target_link_libraries(litert_tensor_api_utils PUBLIC
  EmberLiteRtCpu absl::log absl::status absl::status_builder
  absl::statusor absl::source_location)
if(TARGET pthreadpool)
  target_link_libraries(litert_tensor_api_utils PUBLIC pthreadpool)
else()
  target_compile_definitions(litert_tensor_api_utils PRIVATE
    LITERT_TENSOR_NO_PTHREADPOOL)
endif()

add_library(litert_tensor_api_internal STATIC
  "${_tensor}/internal/graph.cc"
  "${_tensor}/internal/graph_probe.cc"
  "${_tensor}/internal/graph_traversal.cc"
  "${_tensor}/internal/shape.cc")
target_include_directories(litert_tensor_api_internal PUBLIC
  "${_lm_generated}" "${EMBER_LITERT_SOURCE_DIR}"
  "${EMBER_LITERT_PREFIX}/include" "${_tensor}" "${TFLITE_SOURCE_DIR}")
target_link_libraries(litert_tensor_api_internal PUBLIC
  litert_tensor_api_utils EmberLiteRtCpu
  absl::flat_hash_map absl::flat_hash_set absl::log absl::status
  absl::statusor absl::strings absl::string_view absl::span)

add_library(litert_tensor_api_core STATIC
  "${_tensor}/tensor.cc" "${_tensor}/buffer.cc")
target_include_directories(litert_tensor_api_core PUBLIC
  "${_lm_generated}" "${EMBER_LITERT_SOURCE_DIR}"
  "${EMBER_LITERT_PREFIX}/include" "${_tensor}" "${TFLITE_SOURCE_DIR}")
target_link_libraries(litert_tensor_api_core PUBLIC
  litert_tensor_api_internal litert_tensor_api_utils
  absl::check absl::log absl::status absl::statusor
  absl::strings absl::string_view absl::span)

add_library(litert_tensor_api_tflite_backend STATIC
  "${_tensor}/backends/tflite/arithmetic_tflite.cc"
  "${_tensor}/backends/tflite/tflite_flatbuffer_conversion.cc")
target_include_directories(litert_tensor_api_tflite_backend PUBLIC
  "${_lm_generated}" "${EMBER_LITERT_SOURCE_DIR}"
  "${EMBER_LITERT_PREFIX}/include" "${_tensor}" "${TFLITE_SOURCE_DIR}")
target_link_libraries(litert_tensor_api_tflite_backend PUBLIC
  litert_tensor_api_core litert_tensor_api_internal litert_tensor_api_utils
  EmberLiteRtCpu flatbuffers::flatbuffers absl::btree absl::log
  absl::status absl::statusor absl::strings absl::string_view absl::span)
