# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
cmake_minimum_required(VERSION 3.20)
project(ros_behavior LANGUAGES C CXX)
find_package(behaviortree_ros2 REQUIRED)
add_executable(rosbehavior behavior.cpp)
target_compile_features(rosbehavior PRIVATE cxx_std_20)
target_link_libraries(rosbehavior PRIVATE behaviortree_ros2::behaviortree_ros2)
install(TARGETS rosbehavior RUNTIME DESTINATION bin)
