// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <cstdio>
#include <memory>
#include <string>

#include <controller_manager/controller_manager.hpp>
#include <rclcpp/rclcpp.hpp>

int main(int argc, char **argv)
{
  const std::string model = R"(<robot name="test">
    <link name="base"/><link name="arm"/>
    <joint name="axis" type="continuous">
      <parent link="base"/><child link="arm"/><axis xyz="0 0 1"/>
    </joint>
    <ros2_control name="test_rig" type="system">
      <hardware><plugin>mock_components/GenericSystem</plugin></hardware>
      <joint name="axis">
        <command_interface name="position"/>
        <state_interface name="position"/>
      </joint>
    </ros2_control></robot>)";
  rclcpp::init(argc, argv);
  {
    auto executor = std::make_shared<rclcpp::executors::SingleThreadedExecutor>();
    controller_manager::ControllerManager manager(executor, model, true);
    if (!manager.is_resource_manager_initialized() ||
      manager.get_update_rate() == 0 || !manager.get_loaded_controllers().empty()) {
      return 1;
    }
  }
  rclcpp::shutdown();
  std::puts("CHECK-ROS-CONTROL");
  return 0;
}
