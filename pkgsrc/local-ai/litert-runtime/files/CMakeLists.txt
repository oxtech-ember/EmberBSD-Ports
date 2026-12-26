# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
cmake_minimum_required(VERSION 3.25)
project(LiteRtCPU LANGUAGES C CXX)
add_subdirectory(litert)
if(CMAKE_SYSTEM_NAME STREQUAL "NetBSD")
  # Drop unused libraries from upstream's aggregate dependency list.
  target_link_options(litert_runtime_c_api_shared_lib PRIVATE "LINKER:--as-needed")
endif()
add_custom_target(litert_cpu_package
    DEPENDS litert_runtime_c_api_shared_lib litert_c_api_dynamic_runtime_helpers)
install(TARGETS litert_c_api_dynamic_runtime_helpers ARCHIVE DESTINATION lib COMPONENT LiteRtCPU)
install(TARGETS litert_runtime_c_api_shared_lib LIBRARY DESTINATION lib COMPONENT LiteRtCPU)
# Ship public headers and the files that they include.
install(DIRECTORY litert/c litert/cc DESTINATION include/litert
    COMPONENT LiteRtCPU FILES_MATCHING PATTERN "*.h"
    PATTERN "internal" EXCLUDE PATTERN "*test*.h" EXCLUDE)
foreach(header IN ITEMS
    litert/c/internal/litert_logging.h
    litert/c/internal/litert_runtime_builtin.h
    litert/c/internal/litert_runtime_c_api.h
    litert/c/internal/litert_scheduling_info.h
    litert/cc/internal/litert_consts.h
    litert/cc/internal/litert_detail.h
    litert/cc/internal/litert_handle.h
    litert/cc/internal/litert_numerics.h
    litert/cc/internal/litert_runtime_proxy.h
    litert/cc/internal/litert_source_location.h
    litert/cc/internal/litert_tensor_buffer_utils.h
    litert/cc/internal/scoped_file.h
    litert/cc/internal/scoped_file_posix.h
    litert/cc/internal/scoped_file_win.h
    litert/cc/internal/scoped_weight_source.h
    litert/core/options.h
    tflite/converter/allocation.h
    tflite/converter/core/api/error_reporter.h)
  get_filename_component(directory "${header}" DIRECTORY)
  install(FILES "${header}" DESTINATION "include/${directory}" COMPONENT LiteRtCPU)
endforeach()
install(FILES "${CMAKE_BINARY_DIR}/include/litert/build_common/build_config.h"
    DESTINATION include/litert/build_common COMPONENT LiteRtCPU)
install(FILES LICENSE DESTINATION share/licenses/litert-runtime COMPONENT LiteRtCPU)
install(FILES EmberLiteRtConfig.cmake DESTINATION lib/cmake/EmberLiteRt COMPONENT LiteRtCPU)

# Some CPU engines need TFLite and LiteRT internals that libLiteRt hides.
# Reuse the targets above. Keep these private archives out of the link path.
if(EMBER_LITERT_CPU_ARCHIVES)
  install(TARGETS
    farmhash fft2d_fftsg fft2d_fftsg2d litert_c_api litert_core litert_core_model
    litert_logging litert_runtime ruy_allocator ruy_apply_multiplier ruy_block_map
    ruy_blocking_counter ruy_context ruy_context_get_ctx ruy_cpuinfo ruy_ctx
    ruy_denormal ruy_frontend ruy_kernel_arm ruy_pack_arm ruy_prepacked_cache
    ruy_prepare_packed_matrices ruy_system_aligned_alloc ruy_thread_pool ruy_trmul
    ruy_tune ruy_wait tensorflow-lite
    ARCHIVE DESTINATION lib/litert COMPONENT LiteRtCPU)
  install(FILES
    "${CMAKE_BINARY_DIR}/litert/core/model/generated/include/tflite/schema/mutable/schema_generated.h"
    DESTINATION include/tflite/schema/mutable COMPONENT LiteRtCPU)
endif()
