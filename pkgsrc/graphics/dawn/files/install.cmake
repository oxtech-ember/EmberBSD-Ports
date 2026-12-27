
# SPDX-License-Identifier: BSD-2-Clause
# Install the shared native API, platform callbacks and dispatch libraries.
set(ember_dawn_libs dawn_native dawn_common dawn_platform dawn_proc dawn_system_utils)
add_custom_target(dawn_package DEPENDS ${ember_dawn_libs})
foreach(lib IN LISTS ember_dawn_libs)
  set_target_properties(${lib} PROPERTIES SOVERSION "${EMBER_DAWN_VERSION}")
  install(TARGETS ${lib} LIBRARY DESTINATION lib COMPONENT EmberDawn)
endforeach()
install(DIRECTORY include/dawn include/webgpu
        "${CMAKE_CURRENT_BINARY_DIR}/gen/include/dawn"
        "${CMAKE_CURRENT_BINARY_DIR}/gen/include/webgpu"
        DESTINATION include COMPONENT EmberDawn FILES_MATCHING
        PATTERN "*.h" PATTERN "wire" EXCLUDE PATTERN "replay" EXCLUDE)
install(FILES DawnConfig.cmake DESTINATION lib/cmake/Dawn COMPONENT EmberDawn)
install(FILES LICENSE third_party/renderdoc/LICENSE.md
        DESTINATION share/licenses/dawn COMPONENT EmberDawn)
install(FILES third_party/webgpu-headers/LICENSE RENAME webgpu-headers-LICENSE
        DESTINATION share/licenses/dawn COMPONENT EmberDawn)
