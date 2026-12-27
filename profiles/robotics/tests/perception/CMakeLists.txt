# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
cmake_minimum_required(VERSION 3.20)
project(emberbsd_perception_tests LANGUAGES CXX)
include(CTest)

set(PCL_SHARED_LIBS ON)
set(PCL_FLANN_REQUIRED_TYPE SHARED)
find_package(PCL CONFIG REQUIRED COMPONENTS common)
find_package(rclcpp CONFIG REQUIRED)
find_package(image_geometry CONFIG REQUIRED)
find_package(depth_image_proc CONFIG REQUIRED)
find_package(pcl_ros CONFIG REQUIRED)
find_package(pcl_conversions CONFIG REQUIRED)

add_executable(rosperception cloud.cpp)
target_compile_features(rosperception PRIVATE cxx_std_20)
target_include_directories(rosperception PRIVATE ${depth_image_proc_INCLUDE_DIRS})
target_link_directories(rosperception PRIVATE ${PCL_LIBRARY_DIRS})
target_link_libraries(rosperception PRIVATE rclcpp::rclcpp
    image_geometry::image_geometry ${depth_image_proc_LIBRARIES}
    pcl_ros::pcl_ros_tf pcl_conversions::pcl_conversions)
add_test(NAME rosperception COMMAND rosperception)
install(TARGETS rosperception RUNTIME DESTINATION bin)

find_package(geometry_msgs CONFIG REQUIRED)
find_package(tf2_ros CONFIG REQUIRED)
find_package(nav_msgs CONFIG REQUIRED)
find_package(rclcpp_components CONFIG REQUIRED)
find_package(rtabmap_msgs CONFIG REQUIRED)
add_executable(rosslam slam.cpp)
target_compile_features(rosslam PRIVATE cxx_std_20)
target_link_directories(rosslam PRIVATE ${PCL_LIBRARY_DIRS})
target_link_libraries(rosslam PRIVATE rclcpp::rclcpp rclcpp_components::component_manager
    tf2_ros::tf2_ros geometry_msgs::geometry_msgs pcl_conversions::pcl_conversions
    nav_msgs::nav_msgs rtabmap_msgs::rtabmap_msgs)
add_test(NAME rosslam COMMAND rosslam)
install(TARGETS rosslam RUNTIME DESTINATION bin)
