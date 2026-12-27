# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted).
cmake_minimum_required(VERSION 3.20)
project(emberbsd_mapping_tests LANGUAGES CXX)

include(CTest)
find_package(GTSAM CONFIG REQUIRED)
set(PCL_SHARED_LIBS ON)
set(PCL_FLANN_REQUIRED_TYPE SHARED)
find_package(PCL CONFIG REQUIRED COMPONENTS common filters)
find_package(RTABMap CONFIG REQUIRED COMPONENTS core utilite)

add_executable(mapping-pose2 pose2.cpp)
target_compile_features(mapping-pose2 PRIVATE cxx_std_17)
target_link_libraries(mapping-pose2 PRIVATE gtsam)
add_test(NAME mapping-pose2 COMMAND mapping-pose2)

add_executable(mapping-pcl-filter pcl-filter.cpp)
target_compile_features(mapping-pcl-filter PRIVATE cxx_std_17)
# Boost.Iostreams lists compression libraries by linker name.
target_link_directories(mapping-pcl-filter PRIVATE ${PCL_LIBRARY_DIRS})
target_link_libraries(mapping-pcl-filter PRIVATE pcl_common pcl_filters)
add_test(NAME mapping-pcl-filter COMMAND mapping-pcl-filter)

add_executable(mapping-rtabmap-map rtabmap-map.cpp)
target_compile_features(mapping-rtabmap-map PRIVATE cxx_std_17)
target_link_directories(mapping-rtabmap-map PRIVATE ${PCL_LIBRARY_DIRS})
target_link_libraries(mapping-rtabmap-map PRIVATE rtabmap::core)
add_test(NAME mapping-rtabmap-map COMMAND mapping-rtabmap-map)

install(TARGETS mapping-pose2 mapping-pcl-filter mapping-rtabmap-map
  RUNTIME DESTINATION bin)
