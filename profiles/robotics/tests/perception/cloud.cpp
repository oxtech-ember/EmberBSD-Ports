// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD (AI-assisted).
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <limits>
#include <memory>

#include <depth_image_proc/point_cloud_xyz.hpp>
#include <image_geometry/pinhole_camera_model.hpp>
#include <pcl_conversions/pcl_conversions.h>
#include <pcl_ros/transforms.hpp>
#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/point_cloud2_iterator.hpp>

using namespace std::chrono_literals;
using sensor_msgs::msg::CameraInfo;
using sensor_msgs::msg::Image;
using sensor_msgs::msg::PointCloud2;

// A maximum-range return stores its X coordinate in the distance field.
static bool
check_range(const Eigen::Matrix4f &move)
{
    using sensor_msgs::msg::PointField;
    PointCloud2 cloud;
    cloud.height = 1;
    sensor_msgs::PointCloud2Modifier layout(cloud);
    layout.setPointCloud2Fields(4,
        "x", 1, PointField::FLOAT32, "y", 1, PointField::FLOAT32,
        "z", 1, PointField::FLOAT32, "distance", 1, PointField::FLOAT32);
    layout.resize(1);
    float values[] = {std::numeric_limits<float>::quiet_NaN(), 0, 2, 5};
    if (cloud.data.size() != sizeof(values))
        return false;
    std::memcpy(cloud.data.data(), values, sizeof(values));
    pcl_ros::transformPointCloud(move, cloud, cloud);
    std::memcpy(values, cloud.data.data(), sizeof(values));
    return std::isnan(values[0]) && values[3] == 8;
}

static bool
check_cloud()
{
    auto source = std::make_shared<rclcpp::Node>("depth_test");
    auto depth = std::make_shared<depth_image_proc::PointCloudXyzNode>(
        rclcpp::NodeOptions{});
    auto images = source->create_publisher<Image>("image_rect", 2);
    auto cameras = source->create_publisher<CameraInfo>("camera_info", 2);
    PointCloud2::ConstSharedPtr result;
    auto points = source->create_subscription<PointCloud2>("points", 2,
        [&](PointCloud2::ConstSharedPtr msg) { result = msg; });

    CameraInfo info;
    info.header.frame_id = "optical";
    info.width = info.height = 3;
    info.distortion_model = "plumb_bob";
    info.d.resize(5);
    info.k = {2, 0, 1, 0, 2, 1, 0, 0, 1};
    info.r = {1, 0, 0, 0, 1, 0, 0, 0, 1};
    info.p = {2, 0, 1, 0, 0, 2, 1, 0, 0, 0, 1, 0};
    image_geometry::PinholeCameraModel model;
    model.fromCameraInfo(info);
    auto ray = model.projectPixelTo3dRay(cv::Point2d(2, 1));

    Image image;
    image.width = image.height = 3;
    image.encoding = "16UC1";
    image.step = image.width * sizeof(uint16_t);
    const uint16_t mm[] = {0, 2000, 2000, 2000, 2000, 2000, 2000, 2000, 2000};
    image.data.resize(sizeof(mm));
    std::memcpy(image.data.data(), mm, sizeof(mm));

    rclcpp::executors::SingleThreadedExecutor exec;
    exec.add_node(source);
    exec.add_node(depth);
    auto until = std::chrono::steady_clock::now() + 15s;
    while (rclcpp::ok() && !result && std::chrono::steady_clock::now() < until) {
        info.header.stamp = source->now();
        image.header = info.header;
        cameras->publish(info);
        images->publish(image);
        exec.spin_some();
        if (!result)
            rclcpp::sleep_for(20ms);
    }
    if (!result || result->width != 3 || result->height != 3 ||
        result->header.frame_id != info.header.frame_id) {
        std::cerr << "No valid organized cloud from the depth node\n";
        return false;
    }
    Eigen::Matrix4f move = Eigen::Matrix4f::Identity();
    move(0, 3) = 3;
    PointCloud2 shifted;
    pcl_ros::transformPointCloud(move, *result, shifted);
    pcl::PointCloud<pcl::PointXYZ> cloud;
    pcl::fromROSMsg(shifted, cloud);
    if (cloud.size() != 9 || !std::isnan(cloud[0].z))
        return false;
    const auto &p = cloud.at(2, 1);
    return ray.x == 0.5 && ray.y == 0 && ray.z == 1 &&
        p.x == 4 && p.y == 0 && p.z == 2 && cloud.at(1, 1).x == 3 &&
        check_range(move);
}

int
main(int argc, char **argv)
{
    rclcpp::init(argc, argv);
    bool ok = check_cloud();
    rclcpp::shutdown();
    return ok ? 0 : 1;
}
