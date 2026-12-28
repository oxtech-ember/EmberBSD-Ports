// SPDX-License-Identifier: BSD-2-Clause
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <memory>
#include <string>
#include <unistd.h>

#include <moveit_msgs/msg/planning_scene.hpp>
#include <rclcpp/rclcpp.hpp>
#include <warehouse_ros/database_loader.h>

using Scene = moveit_msgs::msg::PlanningScene;

static bool
check(const char *path)
{
  auto node = std::make_shared<rclcpp::Node>("ros_warehouse");
  node->declare_parameter<std::string>(
    "warehouse_plugin", "warehouse_ros_sqlite::DatabaseConnection");
  node->declare_parameter<std::string>("warehouse_host", path);
  node->declare_parameter<int>("warehouse_port", 0);
  warehouse_ros::DatabaseLoader loader(node);
  for (int pass = 0; pass < 2; ++pass) {
    auto db = loader.loadDatabase();
    if (!db)
      return false;
    if (!db->connect())
      return false;
    auto scenes = db->openCollection<Scene>("moveit", "planning_scenes");
    if (pass == 0) {
      Scene scene;
      scene.name = "workcell";
      scene.robot_model_name = "one_joint";
      auto meta = scenes.createMetadata();
      meta->append("name", scene.name);
      scenes.insert(scene, meta);
      if (scenes.count() != 1)
        return false;
    } else {
      auto query = scenes.createQuery();
      query->append("name", std::string("workcell"));
      const auto rows = scenes.queryList(query);
      if (rows.size() != 1 || rows[0]->name != "workcell" ||
          rows[0]->robot_model_name != "one_joint" ||
          scenes.removeMessages(query) != 1 || scenes.count() != 0)
        return false;
    }
  }
  return true;
}

int
main(int argc, char **argv)
{
  rclcpp::init(argc, argv);
  char file[] = "/tmp/ros_warehouse.XXXXXX";
  int fd = mkstemp(file);
  if (fd == -1)
    return EXIT_FAILURE;
  close(fd);
  bool ok = false;
  try {
    ok = check(file);
  } catch (const std::exception &error) {
    std::cerr << error.what() << '\n';
  }
  unlink(file);
  rclcpp::shutdown();
  if (!ok)
    return EXIT_FAILURE;
  std::cout << "SQLite plugin saved, reopened, read and removed a planning scene\n";
  return EXIT_SUCCESS;
}
