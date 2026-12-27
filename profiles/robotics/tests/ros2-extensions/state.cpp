// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <cmath>
#include <cstdio>
#include <string_view>

#include <robot_localization/ekf.hpp>
#include <robot_localization/filter_common.hpp>
#include <realtime_tools/realtime_helpers.hpp>
#include <rcpputils/thread_name.hpp>

// The default EmberBSD policy restricts CPU affinity changes.
static int check_affinity()
{
  for (int core : {0, -1}) {
    const auto result = realtime_tools::set_current_thread_affinity(core);
    if (!result.first) {
      std::fprintf(stderr, "Cannot set CPU affinity to %d: %s\n", core, result.second.c_str());
      return 4;
    }
  }
  std::puts("CHECK-ROS-AFFINITY");
  return 0;
}

int main(int argc, char **argv)
{
  if (argc == 2 && std::string_view(argv[1]) == "--affinity") return check_affinity();
  if (argc != 1) return 2;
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
  return 0;
}
