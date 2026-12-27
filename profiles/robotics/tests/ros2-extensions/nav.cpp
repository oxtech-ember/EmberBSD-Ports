// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <fstream>
#include <string>
#include <system_error>
#include <vector>

#include <nav_msgs/msg/occupancy_grid.hpp>
#include <nav2_map_server/map_io.hpp>
#include <nav2_navfn_planner/navfn.hpp>

namespace
{

constexpr int kSide = 64;
constexpr double kResolution = 0.05;
constexpr double kOriginX = -2.0;
constexpr double kOriginY = 3.5;
constexpr double kOriginYaw = 0.5;
constexpr int kWallX = 32;
constexpr int kGapFirstGridY = 41;
constexpr int kGapLastGridY = 47;

class TemporaryDirectory
{
public:
  TemporaryDirectory()
  {
    std::error_code error;
    const auto base = std::filesystem::temp_directory_path(error);
    if (error) {
      return;
    }

    std::string pattern = (base / "ember-nav-map-XXXXXX").string();
    std::vector<char> buffer(pattern.begin(), pattern.end());
    buffer.push_back('\0');
    const char * result = ::mkdtemp(buffer.data());
    if (result != nullptr) {
      path_ = result;
    }
  }

  ~TemporaryDirectory()
  {
    if (!path_.empty()) {
      std::error_code error;
      std::filesystem::remove_all(path_, error);
    }
  }

  const std::filesystem::path & path() const
  {
    return path_;
  }

private:
  std::filesystem::path path_;
};

bool writePgm(const std::filesystem::path & path)
{
  std::vector<std::uint8_t> pixels(kSide * kSide, 255);
  for (int image_y = 0; image_y < kSide; ++image_y) {
    // PGM rows run top-to-bottom. Leave a gap that becomes grid rows 41..47
    // after Nav2 flips the image to the OccupancyGrid's bottom-left origin.
    if (image_y < kSide - 1 - kGapLastGridY ||
      image_y > kSide - 1 - kGapFirstGridY)
    {
      pixels[image_y * kSide + kWallX] = 0;
    }
  }

  std::ofstream image(path, std::ios::binary);
  if (!image) {
    return false;
  }
  image << "P5\n" << kSide << ' ' << kSide << "\n255\n";
  image.write(
    reinterpret_cast<const char *>(pixels.data()),
    static_cast<std::streamsize>(pixels.size()));
  image.close();
  return !image.fail();
}

bool writeYaml(
  const std::filesystem::path & path,
  const std::string & image_name,
  const std::string & resolution = "0.05")
{
  std::ofstream yaml(path);
  if (!yaml) {
    return false;
  }
  yaml << "image: " << image_name << '\n'
       << "resolution: " << resolution << '\n'
       << "origin: [" << kOriginX << ", " << kOriginY << ", " << kOriginYaw << "]\n"
       << "negate: 0\n"
       << "occupied_thresh: 0.65\n"
       << "free_thresh: 0.196\n"
       << "mode: trinary\n";
  yaml.close();
  return !yaml.fail();
}

}  // namespace

int main()
{
  TemporaryDirectory scratch;
  if (scratch.path().empty()) {
    return 1;
  }

  const auto image_path = scratch.path() / "map.pgm";
  const auto yaml_path = scratch.path() / "map.yaml";
  if (!writePgm(image_path) || !writeYaml(yaml_path, image_path.filename().string())) {
    return 2;
  }

  nav_msgs::msg::OccupancyGrid map;
  if (nav2_map_server::loadMapFromYaml(yaml_path.string(), map) !=
    nav2_map_server::LOAD_MAP_SUCCESS)
  {
    return 3;
  }
  if (map.info.width != kSide || map.info.height != kSide) {
    return 4;
  }
  if (std::abs(map.info.resolution - kResolution) > 1.0e-6 ||
    std::abs(map.info.origin.position.x - kOriginX) > 1.0e-6 ||
    std::abs(map.info.origin.position.y - kOriginY) > 1.0e-6 ||
    std::abs(map.info.origin.orientation.z - std::sin(kOriginYaw / 2.0)) > 1.0e-6 ||
    std::abs(map.info.origin.orientation.w - std::cos(kOriginYaw / 2.0)) > 1.0e-6)
  {
    return 5;
  }

  for (int y = 0; y < kSide; ++y) {
    const auto occupancy = map.data[y * kSide + kWallX];
    const bool is_gap = y >= kGapFirstGridY && y <= kGapLastGridY;
    if ((is_gap && occupancy != 0) || (!is_gap && occupancy != 100)) {
      return 6;
    }
  }
  if (map.data[16 * kSide + kWallX] != 100 || map.data[44 * kSide + kWallX] != 0) {
    return 7;
  }

  const auto invalid_yaml = scratch.path() / "invalid.yaml";
  if (!writeYaml(invalid_yaml, "map.pgm", "not-a-number") ||
    nav2_map_server::loadMapFromYaml(invalid_yaml.string(), map) !=
    nav2_map_server::INVALID_MAP_METADATA)
  {
    return 8;
  }

  const auto missing_image_yaml = scratch.path() / "missing-image.yaml";
  if (!writeYaml(missing_image_yaml, "missing.pgm") ||
    nav2_map_server::loadMapFromYaml(missing_image_yaml.string(), map) !=
    nav2_map_server::INVALID_MAP_DATA)
  {
    return 9;
  }

  // Reload the valid map because the invalid-data check above leaves its output unspecified.
  if (nav2_map_server::loadMapFromYaml(yaml_path.string(), map) !=
    nav2_map_server::LOAD_MAP_SUCCESS)
  {
    return 10;
  }
  if (map.data.size() != kSide * kSide) return 11;
  std::vector<unsigned char> costmap(map.data.size());
  for (std::size_t i = 0; i < map.data.size(); ++i) {
    costmap[i] = map.data[i] == 100 ? 254 : 0;
  }

  nav2_navfn_planner::NavFn planner(kSide, kSide);
  int start[] = {8, 16};
  int goal[] = {55, 16};
  planner.setCostmap(costmap.data());
  planner.setStart(start);
  planner.setGoal(goal);
  if (!planner.calcNavFnAstar([] {return false;})) {
    return 11;
  }
  const int length = planner.calcPath(4 * kSide * kSide);
  if (length <= 0) {
    return 12;
  }

  bool crossed = false;
  for (int i = 0; i < length; ++i) {
    const float x = planner.getPathX()[i];
    const float y = planner.getPathY()[i];
    if (!std::isfinite(x) || !std::isfinite(y) || x < 0 || y < 0 ||
      x >= kSide || y >= kSide)
    {
      return 13;
    }
    if (std::abs(x - kWallX) <= 0.5) {
      if (y < kGapFirstGridY - 0.5 || y > kGapLastGridY + 0.5) {
        return 14;
      }
      crossed = true;
    }
  }
  if (!crossed) {
    return 15;
  }

  std::puts("CHECK-ROS-NAV-MAP-NAVFN");
  return 0;
}
