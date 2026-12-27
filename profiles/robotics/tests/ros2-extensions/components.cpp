// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <cstdio>
#include <memory>
#include <string>

#include <rclcpp/rclcpp.hpp>
#include <rclcpp_components/component_manager.hpp>

static bool check()
{
  auto executor = std::make_shared<rclcpp::executors::SingleThreadedExecutor>();
  rclcpp_components::ComponentManager manager(executor);
  for (const char *package : {"nav2_map_server", "nav2_amcl", "nav2_behaviors",
                              "nav2_velocity_smoother", "nav2_collision_monitor"}) {
    auto resources = manager.get_component_resources(package);
    if (resources.empty()) return false;
    for (const auto & resource : resources) {
      auto factory = manager.create_component_factory(resource);
      if (!factory) return false;
      auto instance = factory->create_node_instance(rclcpp::NodeOptions());
      if (!instance.get_node_base_interface()) return false;
      std::printf("Loaded %s\n", resource.first.c_str());
    }
  }
  return true;
}

int main(int argc, char **argv)
{
  rclcpp::init(argc, argv);
  bool ok = check();
  rclcpp::shutdown();
  if (ok) std::puts("CHECK-NAV-COMPONENTS");
  return ok ? 0 : 1;
}
