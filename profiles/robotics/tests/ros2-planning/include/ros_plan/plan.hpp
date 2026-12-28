// SPDX-License-Identifier: BSD-2-Clause
#ifndef ROS_PLAN__PLAN_HPP_
#define ROS_PLAN__PLAN_HPP_

#include <string>
#include <vector>

namespace ros_plan
{
std::vector<double> planPath(const std::string& urdf_path, const std::string& srdf_path);
}

#endif  // ROS_PLAN__PLAN_HPP_
