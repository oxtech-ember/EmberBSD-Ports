// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <cmath>
#include <cstdio>

#include <robot_localization/ekf.hpp>
#include <robot_localization/filter_common.hpp>
#include <realtime_tools/realtime_helpers.hpp>
#include <rcpputils/thread_name.hpp>

int main()
{
  using namespace robot_localization;
  Ekf filter;
  Eigen::VectorXd state = Eigen::VectorXd::Zero(STATE_SIZE);
  state[StateMemberVx] = 4.0;
  filter.setState(state);
  filter.predict(rclcpp::Time(1, 0), rclcpp::Duration::from_seconds(0.5));
  const double x = filter.getState()[StateMemberX];
  if (!std::isfinite(x) || std::abs(x - 2.0) > 1e-8) {
    return 1;
  }
  std::puts("CHECK-ROS-EKF");
  if (!realtime_tools::set_current_thread_name("test%03d").first ||
    rcpputils::get_thread_name() != "test%03d") {
    return 2;
  }
  if (realtime_tools::set_current_thread_affinity(1000000).first) {
    return 3;
  }
  if (!realtime_tools::set_current_thread_affinity(0).first ||
    !realtime_tools::set_current_thread_affinity(-1).first) {
    return 4;
  }
  std::puts("CHECK-ROS-AFFINITY");
  return 0;
}
