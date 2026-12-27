# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
cmake_minimum_required(VERSION 3.20)
project(ros2_data LANGUAGES CXX)
include(CTest)
find_package(cv_bridge CONFIG REQUIRED)
find_package(image_transport CONFIG REQUIRED)
find_package(rclcpp CONFIG REQUIRED)
find_package(rosbag2_cpp CONFIG REQUIRED)
find_package(rosbag2_storage_mcap CONFIG REQUIRED)
find_package(std_msgs CONFIG REQUIRED)

add_executable(rosimage image.cpp)
target_link_libraries(rosimage PRIVATE cv_bridge::cv_bridge
  image_transport::image_transport rclcpp::rclcpp)
add_executable(rosrecord record.cpp)
target_link_libraries(rosrecord PRIVATE rosbag2_cpp::rosbag2_cpp
  rosbag2_storage_mcap::rosbag2_storage_mcap std_msgs::std_msgs)
foreach(program rosrecord rosimage)
  target_compile_features(${program} PRIVATE cxx_std_20)
  add_test(NAME ${program} COMMAND ${program})
endforeach()
install(TARGETS rosimage rosrecord RUNTIME DESTINATION bin)
