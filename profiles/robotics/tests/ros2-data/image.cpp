// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <chrono>
#include <exception>
#include <iostream>
#include <memory>
#include <string>
#include <thread>

#include <cv_bridge/cv_bridge.hpp>
#include <image_transport/image_transport.hpp>
#include <opencv2/core.hpp>
#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/image_encodings.hpp>

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  auto node = std::make_shared<rclcpp::Node>("vision_consumer_smoke");
  image_transport::RequiredInterfaces node_interfaces(*node);

  bool received = false;
  std::string failure;
  auto subscriber = image_transport::create_subscription(
    node_interfaces, "camera/image",
    [&](const sensor_msgs::msg::Image::ConstSharedPtr & message) {
      try {
        if (message->encoding != sensor_msgs::image_encodings::BGR8) {
          failure = "raw transport changed the BGR8 source encoding";
          received = true;
          return;
        }
        auto converted = cv_bridge::toCvCopy(
          *message, sensor_msgs::image_encodings::RGB8);
        const cv::Vec3b pixel = converted->image.at<cv::Vec3b>(0, 0);
        if (pixel != cv::Vec3b(30, 20, 10)) {
          failure = "cv_bridge returned unexpected RGB8 bytes";
        }
      } catch (const std::exception & error) {
        failure = error.what();
      }
      received = true;
    }, "raw", rclcpp::QoS(1));
  auto publisher = image_transport::create_publisher(
    node_interfaces, "camera/image", rclcpp::QoS(1));
  (void)subscriber;  // Keep the raw subscriber alive through the delivery check.

  cv::Mat bgr(1, 1, CV_8UC3);
  bgr.at<cv::Vec3b>(0, 0) = cv::Vec3b(10, 20, 30);
  cv_bridge::CvImage source(
    std_msgs::msg::Header{}, sensor_msgs::image_encodings::BGR8, bgr);
  auto message = source.toImageMsg();

  rclcpp::executors::SingleThreadedExecutor executor;
  executor.add_node(node);
  const auto deadline = std::chrono::steady_clock::now() + std::chrono::seconds(5);
  while (!received && std::chrono::steady_clock::now() < deadline) {
    publisher.publish(*message);
    executor.spin_some();
    std::this_thread::sleep_for(std::chrono::milliseconds(25));
  }

  executor.remove_node(node);
  rclcpp::shutdown();
  if (!received) {
    std::cerr << "Timed out waiting for image_transport delivery\n";
    return 1;
  }
  if (!failure.empty()) {
    std::cerr << failure << '\n';
    return 1;
  }
  return 0;
}
