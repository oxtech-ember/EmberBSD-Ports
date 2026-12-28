// SPDX-License-Identifier: BSD-2-Clause
#include "ros_plan/plan.hpp"

#include <cmath>
#include <memory>
#include <stdexcept>

#include <geometry_msgs/msg/pose.hpp>
#include <moveit/collision_detection_fcl/collision_detector_allocator_fcl.hpp>
#include <moveit/planning_scene/planning_scene.hpp>
#include <moveit/robot_model/robot_model.hpp>
#include <moveit/robot_state/robot_state.hpp>
#include <moveit_msgs/msg/collision_object.hpp>
#include <ompl/base/spaces/RealVectorStateSpace.h>
#include <ompl/geometric/SimpleSetup.h>
#include <ompl/geometric/planners/rrt/RRTConnect.h>
#include <shape_msgs/msg/solid_primitive.hpp>
#include <srdfdom/model.h>
#include <urdf_parser/urdf_parser.hpp>

namespace ros_plan
{
namespace
{
constexpr double kStart = 0.4;
constexpr double kGoal = 1.0;
constexpr unsigned int kSamples = 31;

void setStateAt(moveit::core::RobotState& state, double position)
{
  state.setToDefaultValues();
  state.setVariablePosition("joint1", position);
  state.update();
}

bool addObstacle(planning_scene::PlanningScene& scene, const std::string& frame)
{
  moveit_msgs::msg::CollisionObject object;
  object.header.frame_id = frame;
  object.id = "synthetic_obstacle";

  shape_msgs::msg::SolidPrimitive sphere;
  sphere.type = shape_msgs::msg::SolidPrimitive::SPHERE;
  sphere.dimensions = {0.12};
  geometry_msgs::msg::Pose pose;
  pose.position.x = 1.0;
  pose.orientation.w = 1.0;

  object.primitives.push_back(sphere);
  object.primitive_poses.push_back(pose);
  object.operation = moveit_msgs::msg::CollisionObject::ADD;
  return scene.processCollisionObjectMsg(object);
}
}  // namespace

std::vector<double> planPath(const std::string& urdf_path, const std::string& srdf_path)
{
  const auto urdf_model = urdf::parseURDFFile(urdf_path);
  if (!urdf_model)
  {
    throw std::runtime_error("cannot parse URDF");
  }
  auto srdf_model = std::make_shared<srdf::Model>();
  if (!srdf_model->initFile(*urdf_model, srdf_path))
  {
    throw std::runtime_error("cannot parse SRDF");
  }
  auto model = std::make_shared<moveit::core::RobotModel>(urdf_model, srdf_model);
  if (!model->hasJointModel("joint1") || !model->hasJointModelGroup("arm"))
  {
    throw std::runtime_error("robot model is missing joint1 or arm group");
  }

  planning_scene::PlanningScene scene(model);
  scene.allocateCollisionDetector(
      collision_detection::CollisionDetectorAllocatorFCL::create());
  if (!addObstacle(scene, model->getModelFrame()))
  {
    throw std::runtime_error("cannot add synthetic obstacle");
  }

  namespace ob = ompl::base;
  namespace og = ompl::geometric;
  auto space = std::make_shared<ob::RealVectorStateSpace>(1);
  ob::RealVectorBounds bounds(1);
  bounds.setLow(-1.2);
  bounds.setHigh(1.2);
  space->setBounds(bounds);
  og::SimpleSetup planner(space);
  planner.setStateValidityChecker([&](const ob::State* candidate) {
    moveit::core::RobotState state(model);
    setStateAt(state, candidate->as<ob::RealVectorStateSpace::StateType>()->values[0]);
    return state.satisfiesBounds() && scene.isStateValid(state, "arm");
  });
  ob::ScopedState<> start(space), goal(space);
  start[0] = kStart;
  goal[0] = kGoal;
  planner.setStartAndGoalStates(start, goal);
  planner.setPlanner(std::make_shared<og::RRTConnect>(planner.getSpaceInformation()));
  if (planner.solve(5.0) != ob::PlannerStatus::EXACT_SOLUTION)
  {
    throw std::runtime_error("OMPL did not find an exact route");
  }

  auto& path = planner.getSolutionPath();
  path.interpolate(kSamples);
  if (path.getStateCount() < kSamples || !path.check())
  {
    throw std::runtime_error("planned route failed interpolation or collision checks");
  }
  moveit::core::RobotState blocked(model);
  setStateAt(blocked, 0.0);
  if (!scene.isStateColliding(blocked, "arm"))
  {
    throw std::runtime_error("negative collision control did not detect obstacle");
  }

  std::vector<double> positions;
  positions.reserve(path.getStateCount());
  for (std::size_t index = 0; index < path.getStateCount(); ++index)
  {
    positions.push_back(
        path.getState(index)->as<ob::RealVectorStateSpace::StateType>()->values[0]);
  }
  if (std::abs(positions.front() - kStart) > 1e-4 ||
      std::abs(positions.back() - kGoal) > 1e-4)
  {
    throw std::runtime_error("planned route endpoints do not match requested states");
  }
  return positions;
}
}  // namespace ros_plan
