# SPDX-License-Identifier: BSD-2-Clause
cmake_minimum_required(VERSION 3.20)
project(emberbsd_p2_motion_check LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

if(NOT IS_ABSOLUTE "${MOTION_PREFIX}" OR NOT IS_DIRECTORY "${MOTION_PREFIX}")
  message(FATAL_ERROR "MOTION_PREFIX must be an installed absolute prefix")
endif()

find_package(PkgConfig REQUIRED)
pkg_check_modules(OMPL REQUIRED IMPORTED_TARGET ompl)
pkg_check_modules(KDL REQUIRED IMPORTED_TARGET orocos-kdl)

find_path(OSQP_INCLUDE_DIR osqp/osqp.h
  PATHS "${MOTION_PREFIX}/include" NO_DEFAULT_PATH REQUIRED)
find_path(RUCKIG_INCLUDE_DIR ruckig/ruckig.hpp
  PATHS "${MOTION_PREFIX}/include" NO_DEFAULT_PATH REQUIRED)
find_library(OSQP_LIBRARY NAMES osqp
  PATHS "${MOTION_PREFIX}/lib" NO_DEFAULT_PATH REQUIRED)
find_library(RUCKIG_LIBRARY NAMES ruckig
  PATHS "${MOTION_PREFIX}/lib" NO_DEFAULT_PATH REQUIRED)

add_executable(p2-motion-check motion.cpp)
target_include_directories(p2-motion-check PRIVATE
  "${OSQP_INCLUDE_DIR}" "${RUCKIG_INCLUDE_DIR}")
target_link_libraries(p2-motion-check PRIVATE
  PkgConfig::OMPL PkgConfig::KDL "${OSQP_LIBRARY}" "${RUCKIG_LIBRARY}")
target_link_options(p2-motion-check PRIVATE
  "-Wl,-rpath,/usr/pkg/lib"
  "-Wl,-rpath-link,${MOTION_PREFIX}/lib")
