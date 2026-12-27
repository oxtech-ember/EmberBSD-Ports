// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD (AI-assisted).
#include <chrono>
#include <cmath>
#include <iostream>
#include <memory>
#include <utility>
#include <vector>

#include <pointcloud_to_laserscan/pointcloud_to_laserscan_node.hpp>
#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/laser_scan.hpp>
#include <sensor_msgs/msg/point_cloud2.hpp>
#include <sensor_msgs/point_cloud2_iterator.hpp>

using namespace std::chrono_literals;
using Cloud = sensor_msgs::msg::PointCloud2;
using Scan = sensor_msgs::msg::LaserScan;

struct Point
{
  float x;
  float y;
  float z;
};

static Cloud
make_cloud(const rclcpp::Node & node)
{
  Cloud cloud;
  cloud.header.frame_id = "scan_test_frame";
  cloud.header.stamp = node.now();

  sensor_msgs::PointCloud2Modifier modifier(cloud);
  modifier.setPointCloud2Fields(
    3,
    "x", 1, sensor_msgs::msg::PointField::FLOAT32,
    "y", 1, sensor_msgs::msg::PointField::FLOAT32,
    "z", 1, sensor_msgs::msg::PointField::FLOAT32);

  const std::vector<Point> points{
    {2.0F, 0.0F, 0.0F},  // Valid return in the zero-angle bin.
    {1.0F, 0.0F, 0.0F},  // The nearer return must replace the first one.
    {0.25F, 0.0F, 0.0F},  // Below range_min.
    {1.0F, 0.0F, 2.0F},  // Above max_height.
    {0.0F, 1.5F, 0.0F}   // Outside angle_max.
  };
  modifier.resize(points.size());
  cloud.is_dense = true;

  sensor_msgs::PointCloud2Iterator<float> x(cloud, "x");
  sensor_msgs::PointCloud2Iterator<float> y(cloud, "y");
  sensor_msgs::PointCloud2Iterator<float> z(cloud, "z");
  for (const auto & point : points) {
    *x = point.x;
    *y = point.y;
    *z = point.z;
    ++x;
    ++y;
    ++z;
  }
  return cloud;
}

int
main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);

  auto source = std::make_shared<rclcpp::Node>("pointcloud_scan_test");
  rclcpp::NodeOptions options;
  options.parameter_overrides({
    rclcpp::Parameter("angle_min", -1.0),
    rclcpp::Parameter("angle_max", 1.0),
    rclcpp::Parameter("angle_increment", 1.0),
    rclcpp::Parameter("min_height", -0.5),
    rclcpp::Parameter("max_height", 1.0),
    rclcpp::Parameter("range_min", 0.5),
    rclcpp::Parameter("range_max", 3.0)});
  auto converter = std::make_shared<pointcloud_to_laserscan::PointCloudToLaserScanNode>(options);

  auto cloud_pub = source->create_publisher<Cloud>("cloud_in", rclcpp::SensorDataQoS());
  Scan::ConstSharedPtr received_scan;
  auto scan_sub = source->create_subscription<Scan>(
    "scan", rclcpp::SensorDataQoS(),
    [&received_scan](Scan::ConstSharedPtr scan) {received_scan = std::move(scan);});

  rclcpp::executors::SingleThreadedExecutor executor;
  executor.add_node(source);
  executor.add_node(converter);

  const auto cloud = make_cloud(*source);
  const auto deadline = std::chrono::steady_clock::now() + 12s;
  while (rclcpp::ok() && !received_scan && std::chrono::steady_clock::now() < deadline) {
    auto message = cloud;
    message.header.stamp = source->now();
    cloud_pub->publish(message);
    executor.spin_some();
    if (!received_scan) {
      rclcpp::sleep_for(20ms);
    }
  }

  bool ok = received_scan && received_scan->header.frame_id == "scan_test_frame" &&
    received_scan->ranges.size() == 2 && std::isinf(received_scan->ranges[0]) &&
    std::fabs(received_scan->ranges[1] - 1.0F) < 1e-5F;
  if (!ok) {
    std::cerr << "pointcloud_to_laserscan did not produce the expected two-bin scan";
    if (received_scan) {
      std::cerr << " (frame=" << received_scan->header.frame_id
                << ", ranges=" << received_scan->ranges.size() << ")";
    }
    std::cerr << '\n';
  }

  executor.remove_node(converter);
  executor.remove_node(source);
  converter.reset();
  rclcpp::shutdown();
  (void)scan_sub;
  return ok ? 0 : 1;
}
