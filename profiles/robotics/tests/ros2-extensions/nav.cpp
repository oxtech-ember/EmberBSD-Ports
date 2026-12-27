// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <cmath>
#include <cstdio>
#include <vector>

#include <nav2_navfn_planner/navfn.hpp>

int main()
{
  constexpr int side = 64;
  std::vector<unsigned char> map(side * side, 0);
  for (int y = 0; y < side; ++y) {
    if (y < 41 || y > 47) {
      map[y * side + 32] = 254;
    }
  }
  nav2_navfn_planner::NavFn planner(side, side);
  int start[] = {8, 16};
  int goal[] = {55, 16};
  planner.setCostmap(map.data());
  planner.setStart(start);
  planner.setGoal(goal);
  planner.calcNavFnAstar([] {return false;});
  const int length = planner.calcPath(4 * side * side);
  bool crossed = false;
  for (int i = 0; i < length; ++i) {
    const float x = planner.getPathX()[i];
    const float y = planner.getPathY()[i];
    if (!std::isfinite(x) || !std::isfinite(y) || x < 0 || y < 0 ||
      x >= side || y >= side) {
      return 1;
    }
    if (std::abs(x - 32) <= 0.5) {
      if (y < 40.5 || y > 47.5) {
        return 2;
      }
      crossed = true;
    }
  }
  if (!crossed) {
    return 3;
  }
  std::puts("CHECK-ROS-NAVFN");
  return 0;
}
