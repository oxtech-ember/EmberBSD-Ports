// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <chrono>
#include <cstdio>
#include <memory>
#include <thread>

#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/string.hpp>
#include <tf2/LinearMath/Transform.hpp>

int main(int argc, char **argv)
{
  const tf2::Transform transform(tf2::Quaternion::getIdentity(), tf2::Vector3(1, 2, 3));
  if (transform(tf2::Vector3(2, 3, 4)) != tf2::Vector3(3, 5, 7)) {
    return 1;
  }
  std::puts("CHECK-TF2");
  rclcpp::init(argc, argv);
  auto node = std::make_shared<rclcpp::Node>("ember_loopback");
  using Message = std_msgs::msg::String;
  bool received = false;
  auto reader = node->create_subscription<Message>(
    "motion", 1, [&](const Message &msg) {received = msg.data == "EmberBSD";});
  auto writer = node->create_publisher<Message>("motion", 1);
  rclcpp::executors::SingleThreadedExecutor executor;
  executor.add_node(node);
  Message message;
  message.data = "EmberBSD";
  const auto deadline = std::chrono::steady_clock::now() + std::chrono::seconds(15);
  while (!received && std::chrono::steady_clock::now() < deadline) {
    writer->publish(message);
    executor.spin_some();
    std::this_thread::sleep_for(std::chrono::milliseconds(20));
  }
  rclcpp::shutdown();
  if (!received) {
    return 2;
  }
  std::puts("CHECK-ROS-MESSAGE");
  return 0;
}
