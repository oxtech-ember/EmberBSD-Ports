// SPDX-License-Identifier: BSD-2-Clause
#include "ros_plan/plan.hpp"

#include <exception>
#include <iostream>

#include <rclcpp/rclcpp.hpp>

int main(int argc, char** argv)
{
  if (argc != 3)
  {
    std::cerr << "usage: ros_plan MODEL.urdf MODEL.srdf\n";
    return 2;
  }

  rclcpp::init(argc, argv);
  int result = 1;
  try
  {
    const auto positions = ros_plan::planPath(argv[1], argv[2]);
    std::cout << "Verified path samples=" << positions.size() << " start="
              << positions.front() << " goal=" << positions.back() << '\n';
    std::cout << "Verified negative collision detected at joint1=0\n";
    result = 0;
  }
  catch (const std::exception& error)
  {
    std::cerr << "Failed plan: " << error.what() << '\n';
  }
  rclcpp::shutdown();
  return result;
}
