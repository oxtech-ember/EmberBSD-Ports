# SPDX-License-Identifier: MIT
# Origin: EmberBSD contributors (AI-assisted).
cmake_minimum_required(VERSION 3.25)
project(EmberLiteRtLmCpu LANGUAGES C CXX)

find_package(absl CONFIG REQUIRED)
find_package(protobuf CONFIG REQUIRED)
find_package(re2 CONFIG REQUIRED)
find_package(flatbuffers CONFIG REQUIRED)
find_package(nlohmann_json CONFIG REQUIRED)
find_package(Eigen3 CONFIG REQUIRED)
find_package(ZLIB REQUIRED)
find_package(minizip CONFIG REQUIRED)

find_package(sentencepiece CONFIG REQUIRED)
find_path(EMBER_MINIZIP_INCLUDE_DIR minizip-ng/ioapi.h REQUIRED)
set(EMBER_LITERT_LM_SOURCE_DIR "${CMAKE_CURRENT_SOURCE_DIR}")
# Link only the private CPU archives from this target's runtime package.
file(GLOB _cpu_archives LIST_DIRECTORIES FALSE "${EMBER_LITERT_PREFIX}/lib/litert/*.a")
if(NOT _cpu_archives)
  message(FATAL_ERROR "Install the LiteRT CPU archives for the target")
endif()
string(JOIN "," _cpu_group ${_cpu_archives})
add_library(EmberLiteRtCpu INTERFACE)
target_link_libraries(EmberLiteRtCpu INTERFACE "$<LINK_GROUP:RESCAN,${_cpu_group}>")

set(TFLITE_SOURCE_DIR "${EMBER_LITERT_SOURCE_DIR}/tflite")
set(_lm_generated "${CMAKE_CURRENT_BINARY_DIR}/generated")
include(litert_tensor.cmake)
add_library(litert_gated_delta_net_cpu STATIC
  "${EMBER_LITERT_SOURCE_DIR}/litert/experimental/custom_ops/gated_delta_net/gated_delta_update_impl.cc"
  "${EMBER_LITERT_SOURCE_DIR}/litert/experimental/custom_ops/gated_delta_net/gated_delta_update_litert_custom_op.cc")
target_include_directories(litert_gated_delta_net_cpu PUBLIC
  "${EMBER_LITERT_SOURCE_DIR}" "${EMBER_LITERT_SOURCE_DIR}/tflite"
  "${EMBER_LITERT_PREFIX}/include")
target_link_libraries(litert_gated_delta_net_cpu PUBLIC
  flatbuffers::flatbuffers Eigen3::Eigen absl::log)

file(MAKE_DIRECTORY "${_lm_generated}/runtime/proto"
                    "${_lm_generated}/runtime/util"
                    "${_lm_generated}/runtime/executor/proto"
                    "${_lm_generated}/schema/core"
                    "${_lm_generated}/tflite/converter/schema")
file(GLOB_RECURSE _lm_proto_rel CONFIGURE_DEPENDS
  RELATIVE "${EMBER_LITERT_LM_SOURCE_DIR}"
  "${EMBER_LITERT_LM_SOURCE_DIR}/runtime/*.proto")
set(_lm_proto_inputs)
set(_lm_proto_outputs)
set(_lm_proto_sources)
foreach(proto IN LISTS _lm_proto_rel)
  list(APPEND _lm_proto_inputs "${EMBER_LITERT_LM_SOURCE_DIR}/${proto}")
  string(REGEX REPLACE "\\.proto$" ".pb" base "${proto}")
  list(APPEND _lm_proto_outputs "${_lm_generated}/${base}.cc"
                                "${_lm_generated}/${base}.h")
  list(APPEND _lm_proto_sources "${_lm_generated}/${base}.cc")
endforeach()
add_custom_command(OUTPUT ${_lm_proto_outputs}
  COMMAND "${EMBER_HOST_PROTOC}"
          "--proto_path=${EMBER_LITERT_LM_SOURCE_DIR}"
          "--cpp_out=${_lm_generated}" ${_lm_proto_inputs}
  DEPENDS ${_lm_proto_inputs} "${EMBER_HOST_PROTOC}" VERBATIM)
set(_tf_schema "${EMBER_LITERT_SOURCE_DIR}/tflite/converter/schema/schema.fbs")
set(_tf_schema_output "${_lm_generated}/tflite/converter/schema/schema_generated.h")
add_custom_command(OUTPUT "${_tf_schema_output}"
  COMMAND "${EMBER_HOST_FLATC}" --cpp --gen-object-api --gen-mutable
          -o "${_lm_generated}/tflite/converter/schema" "${_tf_schema}"
  DEPENDS "${_tf_schema}" "${EMBER_HOST_FLATC}" VERBATIM)
set(_lm_fbs "${EMBER_LITERT_LM_SOURCE_DIR}/schema/core/litertlm_header_schema.fbs")
set(_lm_fbs_output "${_lm_generated}/schema/core/litertlm_header_schema_generated.h")
add_custom_command(OUTPUT "${_lm_fbs_output}"
  COMMAND "${EMBER_HOST_FLATC}" --cpp --gen-object-api --reflect-names --gen-mutable
          -o "${_lm_generated}/schema/core" "${_lm_fbs}"
  DEPENDS "${_lm_fbs}" "${EMBER_HOST_FLATC}" VERBATIM)
add_custom_target(ember_litert_lm_generated
  DEPENDS ${_lm_proto_outputs} "${_lm_fbs_output}" "${_tf_schema_output}")
add_dependencies(litert_tensor_api_utils ember_litert_lm_generated)
add_dependencies(litert_tensor_api_internal ember_litert_lm_generated)
add_dependencies(litert_tensor_api_core ember_litert_lm_generated)
add_dependencies(litert_tensor_api_tflite_backend ember_litert_lm_generated)

include(sources.cmake)
list(TRANSFORM EMBER_LM_SOURCES PREPEND "${EMBER_LITERT_LM_SOURCE_DIR}/"
     OUTPUT_VARIABLE _lm_sources)
add_dependencies(litert_gated_delta_net_cpu ember_litert_lm_generated)

add_library(ember_litert_lm_cpu OBJECT ${_lm_sources} ${_lm_proto_sources})
add_dependencies(ember_litert_lm_cpu ember_litert_lm_generated)
target_compile_features(ember_litert_lm_cpu PUBLIC cxx_std_20)
target_compile_definitions(ember_litert_lm_cpu PUBLIC
  LITERT_LM_VERSION_STRING="${EMBER_LM_VERSION}" ENABLE_SENTENCEPIECE_TOKENIZER=1
  LITERT_DISABLE_GPU LITERT_DISABLE_NPU)
target_include_directories(ember_litert_lm_cpu PUBLIC
  "${_lm_generated}" "${EMBER_LITERT_LM_SOURCE_DIR}"
  "${EMBER_LITERT_SOURCE_DIR}"
  "${EMBER_LITERT_PREFIX}/include" "${EMBER_MINIZIP_INCLUDE_DIR}/minizip-ng")
target_link_libraries(ember_litert_lm_cpu PUBLIC
  EmberLiteRtCpu
  litert_gated_delta_net_cpu
  litert_tensor_api_tflite_backend
  protobuf::libprotobuf re2::re2
  sentencepiece::sentencepiece absl::status_builder absl::flags_parse absl::flags flatbuffers::flatbuffers nlohmann_json::nlohmann_json
  ZLIB::ZLIB MINIZIP::minizip Eigen3::Eigen
  absl::algorithm_container absl::any_invocable absl::check absl::cleanup
  absl::flat_hash_map absl::flat_hash_set absl::log absl::log_globals
  absl::memory absl::random_random absl::status absl::statusor absl::str_format
  absl::strings absl::synchronization absl::time)
set_target_properties(ember_litert_lm_cpu PROPERTIES CXX_EXTENSIONS OFF)

add_executable(ember-litert-lm engine-cli.cc)
target_link_libraries(ember-litert-lm PRIVATE ember_litert_lm_cpu)
set_target_properties(ember-litert-lm PROPERTIES CXX_EXTENSIONS OFF)
target_link_options(ember-litert-lm PRIVATE "LINKER:--as-needed")
install(TARGETS ember-litert-lm RUNTIME DESTINATION bin COMPONENT EmberLiteRt)
