# SPDX-License-Identifier: BSD-2-Clause
cmake_minimum_required(VERSION 3.20)
project(ros_models LANGUAGES CXX)

find_package(eigen3_cmake_module REQUIRED)
find_package(Eigen3 REQUIRED)
find_package(eigen_stl_containers REQUIRED)
find_package(random_numbers REQUIRED)
find_package(srdfdom REQUIRED)
find_package(urdf REQUIRED)
find_package(resource_retriever REQUIRED)
find_package(octomap_msgs REQUIRED)

add_executable(ros_models src/ros_models.cpp)
target_compile_features(ros_models PRIVATE cxx_std_17)
find_package(octomap CONFIG REQUIRED)
find_package(geometric_shapes REQUIRED)
find_package(Bullet CONFIG REQUIRED)
target_link_libraries(ros_models PRIVATE
  eigen_stl_containers::eigen_stl_containers random_numbers::random_numbers
  srdfdom::srdfdom urdf::urdf resource_retriever::resource_retriever
  geometric_shapes::geometric_shapes Bullet::Bullet
  Eigen3::Eigen octomap_msgs::octomap_msgs__rosidl_typesupport_cpp octomap)

install(TARGETS ros_models DESTINATION bin)
install(DIRECTORY data/ DESTINATION share/ros_models)
