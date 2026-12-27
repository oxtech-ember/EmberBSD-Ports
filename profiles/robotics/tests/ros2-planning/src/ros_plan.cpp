// SPDX-License-Identifier: BSD-2-Clause
#include <cmath>
#include <exception>
#include <iostream>
#include <memory>
#include <string>

#include <ompl/base/spaces/RealVectorStateSpace.h>
#include <ompl/geometric/SimpleSetup.h>
#include <ompl/geometric/planners/rrt/RRTConnect.h>
#include <geometry_msgs/msg/pose.hpp>
#include <moveit/collision_detection_fcl/collision_detector_allocator_fcl.hpp>
#include <moveit/planning_scene/planning_scene.hpp>
#include <moveit/robot_model/robot_model.hpp>
#include <moveit/robot_state/robot_state.hpp>
#include <moveit_msgs/msg/collision_object.hpp>
#include <rclcpp/utilities.hpp>
#include <shape_msgs/msg/solid_primitive.hpp>
#include <srdfdom/model.h>
#include <urdf_parser/urdf_parser.hpp>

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
  sphere.dimensions = { 0.12 };
  geometry_msgs::msg::Pose pose;
  pose.position.x = 1.0;
  pose.position.y = 0.0;
  pose.orientation.w = 1.0;

  object.primitives.push_back(sphere);
  object.primitive_poses.push_back(pose);
  object.operation = moveit_msgs::msg::CollisionObject::ADD;
  return scene.processCollisionObjectMsg(object);
}

int checkPlan(int argc, char** argv)
{
  if (argc != 3)
  {
    std::cerr << "usage: ros_plan MODEL.urdf MODEL.srdf\n";
    return 2;
  }

  try
  {
    const auto urdf_model = urdf::parseURDFFile(argv[1]);
    if (!urdf_model)
    {
      std::cerr << "Failed model: cannot parse URDF\n";
      return 1;
    }

    auto srdf_model = std::make_shared<srdf::Model>();
    if (!srdf_model->initFile(*urdf_model, argv[2]))
    {
      std::cerr << "Failed model: cannot parse SRDF\n";
      return 1;
    }

    auto model = std::make_shared<moveit::core::RobotModel>(urdf_model, srdf_model);
    if (!model->hasJointModel("joint1") || !model->hasJointModelGroup("arm"))
    {
      std::cerr << "Failed model: expected joint1 and arm group\n";
      return 1;
    }

    planning_scene::PlanningScene scene(model);
    scene.allocateCollisionDetector(
        collision_detection::CollisionDetectorAllocatorFCL::create());
    if (!addObstacle(scene, model->getModelFrame()))
    {
      std::cerr << "Failed scene: cannot add synthetic obstacle\n";
      return 1;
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
    if (planner.solve(5.0) != ob::PlannerStatus::EXACT_SOLUTION) return 1;
    auto &path = planner.getSolutionPath();
    path.interpolate(kSamples);
    if (path.getStateCount() < kSamples || !path.check()) return 1;

    moveit::core::RobotState blocked(model);
    setStateAt(blocked, 0.0);
    if (!scene.isStateColliding(blocked, "arm"))
    {
      std::cerr << "Failed negative scenario: collision was not detected\n";
      return 1;
    }

    std::cout << "Verified path samples=" << path.getStateCount() << " start=" << kStart
              << " goal=" << kGoal << '\n';
    std::cout << "Verified negative collision detected at joint1=0\n";
  }
  catch (const std::exception& error)
  {
    std::cerr << "Failed exception: " << error.what() << '\n';
    return 1;
  }

  return 0;
}
}  // namespace

int main(int argc, char** argv)
{
  rclcpp::init(argc, argv);
  const int result = checkPlan(argc, argv);
  rclcpp::shutdown();
  return result;
}
