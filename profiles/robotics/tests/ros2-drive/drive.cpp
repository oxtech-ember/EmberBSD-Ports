// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <chrono>
#include <cmath>
#include <cstdio>
#include <future>
#include <memory>
#include <string>
#include <thread>

#include <controller_manager/controller_manager.hpp>
#include <controller_manager_msgs/srv/switch_controller.hpp>
#include <geometry_msgs/msg/twist_stamped.hpp>
#include <nav_msgs/msg/odometry.hpp>
#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/joint_state.hpp>

using namespace std::chrono_literals;
using Command = geometry_msgs::msg::TwistStamped;
using Feedback = sensor_msgs::msg::JointState;
using Odom = nav_msgs::msg::Odometry;
using Result = controller_interface::return_type;
using Clock = std::chrono::steady_clock;

static const char model[] = R"(<robot name="wheels">
  <link name="base_link"/><link name="wheel_l"/><link name="wheel_r"/>
  <joint name="left" type="continuous">
    <parent link="base_link"/><child link="wheel_l"/><axis xyz="0 1 0"/>
  </joint>
  <joint name="right" type="continuous">
    <parent link="base_link"/><child link="wheel_r"/><axis xyz="0 1 0"/>
  </joint>
  <ros2_control name="test_rig" type="system">
    <hardware><plugin>mock_components/GenericSystem</plugin></hardware>
    <joint name="left">
      <command_interface name="velocity"/><state_interface name="velocity"/>
    </joint>
    <joint name="right">
      <command_interface name="velocity"/><state_interface name="velocity"/>
    </joint>
  </ros2_control></robot>)";

static bool close_to(double a, double b)
{
  return std::abs(a - b) < 1e-4;
}

static bool check(const char *parameters)
{
  auto exec = std::make_shared<rclcpp::executors::SingleThreadedExecutor>();
  controller_manager::ControllerManager manager(exec, std::string(model), true);
  auto node = std::make_shared<rclcpp::Node>("test_driver");
  exec->add_node(node);
  auto pub = node->create_publisher<Command>("/drive/cmd_vel", 1);
  Feedback::ConstSharedPtr feedback;
  Odom::ConstSharedPtr odom;
  auto states = node->create_subscription<Feedback>("/joint_states", 1,
    [&](Feedback::ConstSharedPtr msg) { feedback = msg; });
  auto poses = node->create_subscription<Odom>("/drive/odom", 1,
    [&](Odom::ConstSharedPtr msg) { odom = msg; });

  manager.set_parameter(rclcpp::Parameter("drive.params_file", std::string(parameters)));
  if (!manager.load_controller("drive", "diff_drive_controller/DiffDriveController") ||
      !manager.load_controller("states", "joint_state_broadcaster/JointStateBroadcaster") ||
      manager.configure_controller("drive") != Result::OK ||
      manager.configure_controller("states") != Result::OK) {
    std::fputs("Cannot configure wheel plugins\n", stderr);
    return false;
  }
  auto cycle = [&]() {
    exec->spin_some();
    auto now = manager.now();
    const rclcpp::Duration period(10ms);
    manager.read(now, period);
    auto result = manager.update(now, period);
    manager.write(now, period);
    std::this_thread::sleep_for(10ms);
    return result == Result::OK;
  };
  // The manager completes a switch from the control loop.
  auto ready = std::async(std::launch::async, [&] {
    return manager.switch_controller({"states", "drive"}, {},
      controller_manager_msgs::srv::SwitchController::Request::STRICT, true,
      rclcpp::Duration(5s));
  });
  while (ready.wait_for(0ms) != std::future_status::ready) {
    if (!cycle()) return false;
  }
  if (ready.get() != Result::OK) return false;
  auto motion = [&](double v, double w, bool send) {
    feedback.reset();
    odom.reset();
    auto deadline = Clock::now() + 5s;
    while (Clock::now() < deadline) {
      if (send) {
        Command msg;
        msg.header.stamp = node->now();
        msg.twist.linear.x = v;
        msg.twist.angular.z = w;
        pub->publish(msg);
      }
      if (!cycle()) return false;
      if (!feedback || !odom || feedback->velocity.size() != feedback->name.size()) continue;
      bool left = false, right = false;
      for (size_t i = 0; i < feedback->name.size(); ++i) {
        double value = feedback->velocity[i];
        if (feedback->name[i] == "left") left = close_to(value, (v - 0.2 * w) / 0.1);
        if (feedback->name[i] == "right") right = close_to(value, (v + 0.2 * w) / 0.1);
      }
      if (left && right && close_to(odom->twist.twist.linear.x, v) &&
          close_to(odom->twist.twist.angular.z, w)) return true;
    }
    std::fprintf(stderr, "Missing feedback for v=%g w=%g (joints=%d odom=%d)\n",
                 v, w, bool(feedback), bool(odom));
    return false;
  };
  return motion(0.3, 0.0, true) && motion(0.0, 1.0, true) && motion(0.0, 0.0, false);
}

int main(int argc, char **argv)
{
  if (argc != 2) return 2;
  rclcpp::init(argc, argv);
  bool ok = check(argv[1]);
  rclcpp::shutdown();
  if (ok) std::puts("CHECK-ROS-DRIVE");
  return ok ? 0 : 1;
}
