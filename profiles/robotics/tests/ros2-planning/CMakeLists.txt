# SPDX-License-Identifier: BSD-2-Clause
cmake_minimum_required(VERSION 3.16)
project(ros_plan LANGUAGES CXX)


find_package(ompl CONFIG REQUIRED)
find_package(geometry_msgs REQUIRED)
find_package(moveit_core REQUIRED)
find_package(moveit_msgs REQUIRED)
find_package(rclcpp REQUIRED)
find_package(shape_msgs REQUIRED)
find_package(srdfdom REQUIRED)
find_package(urdf REQUIRED)

add_library(ros_plan_core STATIC src/plan.cpp)
target_compile_features(ros_plan_core PUBLIC cxx_std_17)
target_include_directories(ros_plan_core PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)
target_link_libraries(ros_plan_core PUBLIC
  moveit_core::moveit_core ompl::ompl srdfdom::srdfdom urdf::urdf urdfdom::urdf_parser
  ${geometry_msgs_TARGETS} ${moveit_msgs_TARGETS} ${shape_msgs_TARGETS})

if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
  add_executable(ros_plan src/ros_plan.cpp)
  target_compile_features(ros_plan PRIVATE cxx_std_17)
  target_link_libraries(ros_plan PRIVATE ros_plan_core rclcpp::rclcpp)
  install(TARGETS ros_plan RUNTIME DESTINATION bin)
endif()

install(DIRECTORY data DESTINATION share/${PROJECT_NAME})
