# SPDX-License-Identifier: BSD-2-Clause
cmake_minimum_required(VERSION 3.20)
project(ros2_execution LANGUAGES CXX)

add_subdirectory(${CMAKE_CURRENT_SOURCE_DIR}/../ros2-planning
  ${CMAKE_CURRENT_BINARY_DIR}/ros2-planning)

find_package(control_msgs REQUIRED)
find_package(controller_manager REQUIRED)
find_package(controller_manager_msgs REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_action REQUIRED)
find_package(trajectory_msgs REQUIRED)

add_executable(ros_motion src/ros_motion.cpp)
target_compile_features(ros_motion PRIVATE cxx_std_17)
target_link_libraries(ros_motion PRIVATE
  ros_plan_core
  controller_manager::controller_manager
  rclcpp::rclcpp
  rclcpp_action::rclcpp_action
  ${control_msgs_TARGETS}
  ${controller_manager_msgs_TARGETS}
  ${trajectory_msgs_TARGETS})

install(TARGETS ros_motion RUNTIME DESTINATION bin)
install(DIRECTORY data DESTINATION share/${PROJECT_NAME})
