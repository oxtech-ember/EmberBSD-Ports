# SPDX-License-Identifier: BSD-2-Clause
# Origin: AI-assisted.
cmake_minimum_required(VERSION 3.20)
project(otbr_network_rcp_sim LANGUAGES C CXX)

if(NOT DEFINED OPENTHREAD_SOURCE_DIR)
    message(FATAL_ERROR "Set OPENTHREAD_SOURCE_DIR to TOOLBASE/share/openthread-source")
endif()
if(NOT DEFINED OT_PACKAGE_VERSION OR OT_PACKAGE_VERSION STREQUAL "")
    message(FATAL_ERROR "Set OT_PACKAGE_VERSION from the installed openthread-source provider")
endif()

find_package(MbedTLS 4 CONFIG REQUIRED)

set(OT_PLATFORM simulation CACHE STRING "OpenThread simulation platform" FORCE)
set(OT_APP_CLI OFF CACHE BOOL "Do not build the CLI application" FORCE)
set(OT_APP_NCP OFF CACHE BOOL "Do not build the NCP application" FORCE)
set(OT_APP_RCP ON CACHE BOOL "Build the RCP application" FORCE)
set(OT_FTD OFF CACHE BOOL "Do not build an FTD application" FORCE)
set(OT_MTD OFF CACHE BOOL "Do not build an MTD application" FORCE)
set(OT_RCP ON CACHE BOOL "Enable the RCP" FORCE)
set(OT_CRYPTO_LIB PSA CACHE STRING "Use the SDK Mbed TLS PSA provider" FORCE)
set(OT_EXTERNAL_MBEDTLS "MbedTLS::mbedtls;MbedTLS::mbedx509;MbedTLS::tfpsacrypto"
    CACHE STRING "Use Mbed TLS from the target SDK" FORCE)
set(OT_PACKAGE_VERSION "${OT_PACKAGE_VERSION}" CACHE STRING "OpenThread provider package version" FORCE)
set(OT_LINKER_MAP OFF CACHE BOOL "Do not emit linker map files" FORCE)
set(OT_DOC OFF CACHE BOOL "Do not build documentation" FORCE)
set(BUILD_TESTING OFF CACHE BOOL "Do not build OpenThread tests" FORCE)
set(BUILD_SHARED_LIBS OFF CACHE BOOL "Link the simulator against static OpenThread libraries" FORCE)

add_subdirectory("${OPENTHREAD_SOURCE_DIR}" openthread)
