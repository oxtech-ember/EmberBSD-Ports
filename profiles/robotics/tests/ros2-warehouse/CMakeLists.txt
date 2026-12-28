cmake_minimum_required(VERSION 3.20)
project(ros_warehouse LANGUAGES CXX)

find_package(moveit_msgs REQUIRED)
find_package(rclcpp REQUIRED)
find_package(warehouse_ros REQUIRED)

add_executable(ros_warehouse ros_warehouse.cpp)
target_compile_features(ros_warehouse PRIVATE cxx_std_17)
target_link_libraries(ros_warehouse PRIVATE
  rclcpp::rclcpp warehouse_ros::warehouse_ros ${moveit_msgs_TARGETS})
install(TARGETS ros_warehouse RUNTIME DESTINATION bin)
