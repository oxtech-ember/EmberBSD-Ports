# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
cmake_minimum_required(VERSION 3.22)
project(ros_motion LANGUAGES CXX)

find_package(pinocchio CONFIG REQUIRED)
find_package(fcl CONFIG REQUIRED)

add_executable(ros_motion ros_motion.cpp)
target_compile_features(ros_motion PRIVATE cxx_std_17)
target_link_libraries(ros_motion PRIVATE pinocchio::pinocchio fcl)

install(TARGETS ros_motion RUNTIME DESTINATION bin)
