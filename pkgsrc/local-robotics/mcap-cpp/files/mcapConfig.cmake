# SPDX-License-Identifier: MIT
include(CMakeFindDependencyMacro)
find_dependency(PkgConfig)
pkg_check_modules(MCAP_LZ4 REQUIRED IMPORTED_TARGET liblz4)
pkg_check_modules(MCAP_ZSTD REQUIRED IMPORTED_TARGET libzstd)

get_filename_component(_mcap_prefix "${CMAKE_CURRENT_LIST_DIR}/../../.." ABSOLUTE)
if(NOT TARGET mcap::mcap)
  add_library(mcap::mcap INTERFACE IMPORTED)
  set_target_properties(mcap::mcap PROPERTIES
    INTERFACE_INCLUDE_DIRECTORIES "${_mcap_prefix}/include"
    INTERFACE_COMPILE_FEATURES cxx_std_17
    INTERFACE_LINK_LIBRARIES "PkgConfig::MCAP_LZ4;PkgConfig::MCAP_ZSTD")
endif()
set(mcap_FOUND TRUE)
