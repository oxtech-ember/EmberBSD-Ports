// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD (AI-assisted).
#include <algorithm>
#include <chrono>
#include <cmath>
#include <iostream>
#include <memory>
#include <string>

#include <geometry_msgs/msg/transform_stamped.hpp>
#include <tf2_ros/transform_broadcaster.hpp>
#include <nav_msgs/msg/odometry.hpp>
#include <pcl_conversions/pcl_conversions.h>
#include <rclcpp/rclcpp.hpp>
#include <rclcpp_components/component_manager.hpp>
#include <rtabmap_msgs/srv/get_map.hpp>

using namespace std::chrono_literals;
using nav_msgs::msg::Odometry;
using rtabmap_msgs::srv::GetMap;
using sensor_msgs::msg::PointCloud2;

static bool
check_map(rclcpp_components::ComponentManager &manager)
{
    auto resources = manager.get_component_resources("rtabmap_slam");
    auto entry = std::find_if(resources.begin(), resources.end(),
        [](const auto &item) { return item.first == "rtabmap_slam::CoreWrapper"; });
    if (entry == resources.end()) {
        std::cerr << "Missing RTAB-Map component\n";
        return false;
    }
    auto factory = manager.create_component_factory(*entry);
    if (!factory)
        return false;
    rclcpp::NodeOptions options;
    options.append_parameter_override("database_path", std::string{});
    options.append_parameter_override("frame_id", std::string("base_link"));
    options.append_parameter_override("subscribe_depth", false);
    options.append_parameter_override("subscribe_rgb", false);
    options.append_parameter_override("subscribe_scan_cloud", true);
    options.append_parameter_override("subscribe_odom", true);
    options.append_parameter_override("approx_sync", false);
    options.append_parameter_override("publish_tf", false);
    auto slam = factory->create_node_instance(options);
    auto source = std::make_shared<rclcpp::Node>("map_test");
    auto exec = std::make_shared<rclcpp::executors::SingleThreadedExecutor>();
    exec->add_node(slam.get_node_base_interface());
    exec->add_node(source);

    auto scans = source->create_publisher<PointCloud2>("scan_cloud", 2);
    auto odom = source->create_publisher<Odometry>("odom", 2);
    tf2_ros::TransformBroadcaster frames(*source);
    auto maps = source->create_client<GetMap>("rtabmap/get_map_data");
    if (!maps->wait_for_service(10s)) {
        std::cerr << "Map service unavailable\n";
        return false;
    }
    pcl::PointCloud<pcl::PointXYZ> points;
    for (int i = 0; i < 360; ++i) {
        float angle = i * 0.017453293f;
        points.push_back(pcl::PointXYZ(2 * std::cos(angle), 2 * std::sin(angle), 0));
    }
    PointCloud2 cloud;
    pcl::toROSMsg(points, cloud);
    cloud.header.frame_id = "base_link";
    Odometry pose;
    pose.header.frame_id = "odom";
    pose.child_frame_id = cloud.header.frame_id;
    pose.pose.pose.orientation.w = 1;
    auto request = std::make_shared<GetMap::Request>();
    request->graph_only = true;
    request->optimized = true;
    auto until = std::chrono::steady_clock::now() + 30s;
    while (rclcpp::ok() && std::chrono::steady_clock::now() < until) {
        pose.header.stamp = source->now();
        cloud.header.stamp = pose.header.stamp;
        geometry_msgs::msg::TransformStamped transform;
        transform.header = pose.header;
        transform.child_frame_id = pose.child_frame_id;
        transform.transform.rotation = pose.pose.pose.orientation;
        frames.sendTransform(transform);
        odom->publish(pose);
        scans->publish(cloud);
        exec->spin_some();
        rclcpp::sleep_for(100ms);
        auto result = maps->async_send_request(request);
        if (exec->spin_until_future_complete(result, 10s) !=
            rclcpp::FutureReturnCode::SUCCESS) {
            std::cerr << "Map request failed\n";
            return false;
        }
        auto response = result.get();
        const auto &graph = response->data.graph;
        if (!graph.poses_id.empty() && graph.poses_id.front() > 0 &&
            graph.poses.size() == graph.poses_id.size() &&
            response->data.header.frame_id == "map")
            return true;
    }
    std::cerr << "No mapped pose for the scan and odometry pair\n";
    return false;
}

int
main(int argc, char **argv)
{
    rclcpp::init(argc, argv);
    // Keep the plugin loaded until the executor and its callbacks are gone.
    rclcpp_components::ComponentManager manager;
    bool ok = check_map(manager);
    rclcpp::shutdown();
    return ok ? 0 : 1;
}
