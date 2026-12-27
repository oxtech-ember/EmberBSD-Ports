// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <chrono>
#include <cstdio>
#include <memory>
#include <string>
#include <thread>

#include <rclcpp/rclcpp.hpp>
#include <robot_state_publisher/robot_state_publisher.hpp>
#include <tf2_msgs/msg/tf_message.hpp>

int main(int argc, char **argv)
{
  const std::string model = R"(<robot name="test">
    <link name="base"/><link name="sensor"/>
    <joint name="mount" type="fixed">
      <parent link="base"/><child link="sensor"/><origin xyz="1 2 3"/>
    </joint></robot>)";
  rclcpp::init(argc, argv);
  rclcpp::NodeOptions options;
  options.parameter_overrides({rclcpp::Parameter("robot_description", model)});
  auto source = std::make_shared<robot_state_publisher::RobotStatePublisher>(options);
  auto node = std::make_shared<rclcpp::Node>("check_urdf");
  bool received = false;
  auto reader = node->create_subscription<tf2_msgs::msg::TFMessage>(
    "/tf_static", rclcpp::QoS(1).transient_local(),
    [&](const tf2_msgs::msg::TFMessage &msg) {
      for (const auto &frame : msg.transforms) {
        const auto &v = frame.transform.translation;
        if (frame.header.frame_id == "base" && frame.child_frame_id == "sensor" &&
          v.x == 1 && v.y == 2 && v.z == 3) {
          received = true;
        }
      }
    });
  rclcpp::executors::SingleThreadedExecutor executor;
  executor.add_node(source);
  executor.add_node(node);
  const auto deadline = std::chrono::steady_clock::now() + std::chrono::seconds(15);
  while (!received && std::chrono::steady_clock::now() < deadline) {
    executor.spin_some();
    std::this_thread::sleep_for(std::chrono::milliseconds(20));
  }
  rclcpp::shutdown();
  if (!received) {
    return 1;
  }
  std::puts("CHECK-ROS-URDF-TF");
  return 0;
}
