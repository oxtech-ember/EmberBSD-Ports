# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
cmake_minimum_required(VERSION 3.20)
project(ember_ros2_drive LANGUAGES CXX)
find_package(controller_manager REQUIRED)
find_package(nav_msgs REQUIRED)
find_package(sensor_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(pointcloud_to_laserscan REQUIRED)
add_executable(rosdrive drive.cpp)
target_compile_features(rosdrive PRIVATE cxx_std_20)
target_link_libraries(rosdrive PRIVATE controller_manager::controller_manager
  ${nav_msgs_TARGETS} ${sensor_msgs_TARGETS} ${geometry_msgs_TARGETS})
add_executable(rosscan scan.cpp)
target_compile_features(rosscan PRIVATE cxx_std_20)
target_link_libraries(rosscan PRIVATE pointcloud_to_laserscan::pointcloud_to_laserscan)
install(TARGETS rosdrive rosscan RUNTIME DESTINATION bin)
install(FILES drive.yaml DESTINATION share/rosdrive)
