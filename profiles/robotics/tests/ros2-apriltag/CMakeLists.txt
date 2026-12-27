# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
cmake_minimum_required(VERSION 3.22)
project(synthetic_tag_graph_test LANGUAGES CXX)

find_package(apriltag REQUIRED)
find_package(rclcpp_components REQUIRED)
find_package(tf2_msgs REQUIRED)
find_package(apriltag_msgs REQUIRED)
find_package(rclcpp REQUIRED)
find_package(sensor_msgs REQUIRED)

add_executable(synthetic_tag_graph synthetic_tag_graph.cpp)
target_compile_features(synthetic_tag_graph PRIVATE cxx_std_17)
target_link_libraries(synthetic_tag_graph PRIVATE
  rclcpp_components::component_manager
  ${tf2_msgs_TARGETS}
  apriltag::apriltag
  apriltag_msgs::apriltag_msgs__rosidl_typesupport_cpp
  rclcpp::rclcpp
  sensor_msgs::sensor_msgs
)
install(TARGETS synthetic_tag_graph DESTINATION bin)
