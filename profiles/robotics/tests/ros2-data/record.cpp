// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <cstdlib>
#include <exception>
#include <filesystem>
#include <iostream>
#include <string>

#include <rclcpp/time.hpp>
#include <rosbag2_cpp/reader.hpp>
#include <rosbag2_cpp/writer.hpp>
#include <rosbag2_storage/storage_options.hpp>
#include <std_msgs/msg/string.hpp>

static bool
round_trip(const std::filesystem::path &directory)
{
  rosbag2_storage::StorageOptions options;
  options.uri = (directory / "sample").string();
  options.storage_id = "mcap";
  std_msgs::msg::String message;
  message.data = "EmberBSD MCAP test";
  {
    rosbag2_cpp::Writer writer;
    writer.open(options);
    writer.write(message, "/sample", rclcpp::Time(1, 0, RCL_ROS_TIME));
    writer.close();
  }

  rosbag2_cpp::Reader reader;
  reader.open(options);
  if (!reader.has_next())
    return false;
  auto result = reader.read_next<std_msgs::msg::String>();
  return result.data == message.data && !reader.has_next();
}

int main()
{
  char directory[] = "/tmp/rosrecord.XXXXXX";
  if (!mkdtemp(directory))
    return 1;
  bool ok = false;
  try {
    ok = round_trip(directory);
  } catch (const std::exception &e) {
    std::cerr << e.what() << '\n';
  }
  std::error_code error;
  std::filesystem::remove_all(directory, error);
  return ok && !error ? 0 : 1;
}
