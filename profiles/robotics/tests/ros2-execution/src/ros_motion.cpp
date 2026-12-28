// SPDX-License-Identifier: BSD-2-Clause
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <exception>
#include <fstream>
#include <future>
#include <iostream>
#include <iterator>
#include <memory>
#include <stdexcept>
#include <string>
#include <thread>
#include <utility>
#include <vector>

#include "ros_plan/plan.hpp"

#include <control_msgs/action/follow_joint_trajectory.hpp>
#include <controller_manager/controller_manager.hpp>
#include <controller_manager_msgs/srv/switch_controller.hpp>
#include <rclcpp/rclcpp.hpp>
#include <rclcpp_action/rclcpp_action.hpp>
#include <trajectory_msgs/msg/joint_trajectory_point.hpp>

namespace
{
using namespace std::chrono_literals;
using Follow = control_msgs::action::FollowJointTrajectory;
using GoalHandle = rclcpp_action::ClientGoalHandle<Follow>;
using ResultCode = rclcpp_action::ResultCode;
using ControllerResult = controller_interface::return_type;
using Clock = std::chrono::steady_clock;

constexpr auto kCycle = 10ms;

std::string readFile(const std::string& path)
{
  std::ifstream input(path);
  if (!input)
  {
    throw std::runtime_error("cannot read " + path);
  }
  std::string contents((std::istreambuf_iterator<char>(input)),
                       std::istreambuf_iterator<char>());
  return contents;
}

std::string withControlSystem(std::string urdf)
{
  const auto close = urdf.rfind("</robot>");
  if (close == std::string::npos)
  {
    throw std::runtime_error("URDF has no closing robot element");
  }
  const std::string control = R"(
  <ros2_control name="virtual_arm" type="system">
    <hardware><plugin>mock_components/GenericSystem</plugin></hardware>
    <joint name="joint1">
      <command_interface name="position"/>
      <state_interface name="position">
        <param name="initial_value">0.4</param>
      </state_interface>
    </joint>
  </ros2_control>
)";
  urdf.insert(close, control);
  return urdf;
}

trajectory_msgs::msg::JointTrajectory makeTrajectory(
    const std::vector<double>& positions, double seconds_per_point, bool reverse)
{
  trajectory_msgs::msg::JointTrajectory trajectory;
  trajectory.joint_names = {"joint1"};
  trajectory.points.reserve(positions.size());
  for (std::size_t index = 0; index < positions.size(); ++index)
  {
    const std::size_t source_index = reverse ? positions.size() - index - 1 : index;
    const auto total_nanoseconds = static_cast<std::int64_t>(
        std::llround((static_cast<double>(index) + 1.0) * seconds_per_point * 1e9));
    trajectory_msgs::msg::JointTrajectoryPoint point;
    point.positions = {positions[source_index]};
    point.time_from_start.sec = static_cast<std::int32_t>(total_nanoseconds / 1000000000LL);
    point.time_from_start.nanosec =
        static_cast<std::uint32_t>(total_nanoseconds % 1000000000LL);
    trajectory.points.push_back(std::move(point));
  }
  return trajectory;
}

struct FeedbackState
{
  bool seen = false;
  double actual = 0.0;
};

class MotionCheck
{
public:
  MotionCheck(const std::string& urdf, const std::string& controller_params)
  : executor_(std::make_shared<rclcpp::executors::SingleThreadedExecutor>()),
    manager_(executor_, urdf, true), node_(std::make_shared<rclcpp::Node>("ros_motion_check"))
  {
    executor_->add_node(node_);
    const auto parameter_result = manager_.set_parameter(
        rclcpp::Parameter("joint_trajectory_controller.params_file", controller_params));
    if (!parameter_result.successful)
    {
      throw std::runtime_error("controller manager rejected the JTC parameter file");
    }
    if (!manager_.load_controller(
            "joint_trajectory_controller", "joint_trajectory_controller/JointTrajectoryController") ||
        manager_.configure_controller("joint_trajectory_controller") != ControllerResult::OK)
    {
      throw std::runtime_error("cannot load or configure joint_trajectory_controller");
    }
    auto switch_future = std::async(std::launch::async, [this] {
      return manager_.switch_controller(
          {"joint_trajectory_controller"}, {},
          controller_manager_msgs::srv::SwitchController::Request::STRICT, true,
          rclcpp::Duration(5s));
    });
    if (!pumpUntil(switch_future, 6s) || switch_future.get() != ControllerResult::OK)
    {
      throw std::runtime_error("cannot activate joint_trajectory_controller");
    }

    client_ = rclcpp_action::create_client<Follow>(
        node_, "/joint_trajectory_controller/follow_joint_trajectory");
    const auto deadline = Clock::now() + 5s;
    while (!client_->wait_for_action_server(0ms) && Clock::now() < deadline)
    {
      if (!cycle())
      {
        throw std::runtime_error("controller update failed while waiting for action server");
      }
    }
    if (!client_->action_server_is_ready())
    {
      throw std::runtime_error("FollowJointTrajectory action server did not become ready");
    }
  }

  bool execute(const trajectory_msgs::msg::JointTrajectory& trajectory)
  {
    FeedbackState feedback;
    auto options = rclcpp_action::Client<Follow>::SendGoalOptions();
    options.feedback_callback = [&feedback](
        GoalHandle::SharedPtr, const std::shared_ptr<const Follow::Feedback> message) {
      if (!message->actual.positions.empty())
      {
        feedback.seen = true;
        feedback.actual = message->actual.positions.front();
      }
    };
    Follow::Goal goal;
    goal.trajectory = trajectory;
    goal.goal_time_tolerance.sec = 5;

    auto accepted = client_->async_send_goal(goal, options);
    if (!pumpUntil(accepted, 5s))
    {
      std::fputs("Timed out waiting for trajectory goal acceptance\n", stderr);
      return false;
    }
    const auto handle = accepted.get();
    if (!handle)
    {
      std::fputs("FollowJointTrajectory rejected the planned route\n", stderr);
      return false;
    }
    auto result = client_->async_get_result(handle);
    if (!pumpUntil(result, 12s))
    {
      std::fputs("Timed out waiting for trajectory completion\n", stderr);
      return false;
    }
    const auto wrapped = result.get();
    return wrapped.code == ResultCode::SUCCEEDED && wrapped.result &&
           wrapped.result->error_code == Follow::Result::SUCCESSFUL && feedback.seen &&
           std::abs(feedback.actual - trajectory.points.back().positions.front()) < 0.05;
  }

  bool cancelAfterFeedback(const trajectory_msgs::msg::JointTrajectory& trajectory)
  {
    FeedbackState feedback;
    auto options = rclcpp_action::Client<Follow>::SendGoalOptions();
    options.feedback_callback = [&feedback](
        GoalHandle::SharedPtr, const std::shared_ptr<const Follow::Feedback> message) {
      if (!message->actual.positions.empty())
      {
        feedback.seen = true;
        feedback.actual = message->actual.positions.front();
      }
    };
    Follow::Goal goal;
    goal.trajectory = trajectory;
    goal.goal_time_tolerance.sec = 5;

    auto accepted = client_->async_send_goal(goal, options);
    if (!pumpUntil(accepted, 5s))
    {
      std::fputs("Timed out waiting for cancel test goal acceptance\n", stderr);
      return false;
    }
    const auto handle = accepted.get();
    if (!handle)
    {
      std::fputs("FollowJointTrajectory rejected the cancel test goal\n", stderr);
      return false;
    }
    auto result = client_->async_get_result(handle);

    const auto starting_position = trajectory.points.front().positions.front();
    const auto movement_deadline = Clock::now() + 4s;
    bool moved = false;
    while (Clock::now() < movement_deadline && result.wait_for(0ms) != std::future_status::ready)
    {
      if (!cycle()) return false;
      if (feedback.seen && std::abs(feedback.actual - starting_position) > 0.05)
      {
        moved = true;
        break;
      }
    }
    if (!moved)
    {
      std::fputs("Cancel test did not observe motion in action feedback\n", stderr);
      return false;
    }

    auto cancel = client_->async_cancel_goal(handle);
    if (!pumpUntil(cancel, 3s))
    {
      std::fputs("Timed out waiting for action cancel acknowledgement\n", stderr);
      return false;
    }
    if (!cancel.get() || cancel.get()->goals_canceling.empty())
    {
      std::fputs("Action server did not accept the cancel request\n", stderr);
      return false;
    }
    if (!pumpUntil(result, 5s))
    {
      std::fputs("Timed out waiting for canceled trajectory result\n", stderr);
      return false;
    }
    return result.get().code == ResultCode::CANCELED && feedback.seen &&
           std::abs(feedback.actual - starting_position) > 0.05;
  }

private:
  template<typename Future>
  bool pumpUntil(Future& future, std::chrono::milliseconds timeout)
  {
    const auto deadline = Clock::now() + timeout;
    while (future.wait_for(0ms) != std::future_status::ready && Clock::now() < deadline)
    {
      if (!cycle()) return false;
    }
    return future.wait_for(0ms) == std::future_status::ready;
  }

  bool cycle()
  {
    executor_->spin_some();
    const auto now = manager_.now();
    const rclcpp::Duration period(kCycle);
    manager_.read(now, period);
    if (manager_.update(now, period) != ControllerResult::OK)
    {
      return false;
    }
    manager_.write(now, period);
    std::this_thread::sleep_for(kCycle);
    return true;
  }

  std::shared_ptr<rclcpp::executors::SingleThreadedExecutor> executor_;
  controller_manager::ControllerManager manager_;
  rclcpp::Node::SharedPtr node_;
  rclcpp_action::Client<Follow>::SharedPtr client_;
};

int run(const std::string& plan_directory, const std::string& controller_params)
{
  const auto urdf_path = plan_directory + "/one_joint.urdf";
  const auto srdf_path = plan_directory + "/one_joint.srdf";
  const auto positions = ros_plan::planPath(urdf_path, srdf_path);
  std::cout << "CHECK-MOTION-PLAN samples=" << positions.size() << '\n';
  std::cout << "CHECK-MOTION-COLLISION joint1=0\n";
  MotionCheck check(withControlSystem(readFile(urdf_path)), controller_params);

  const auto planned = makeTrajectory(positions, 0.05, false);
  if (!check.execute(planned))
  {
    std::fputs("Planned FollowJointTrajectory execution failed\n", stderr);
    return 1;
  }
  std::cout << "CHECK-MOTION-EXECUTED samples=" << positions.size() << '\n';

  const auto reverse = makeTrajectory(positions, 0.2, true);
  if (!check.cancelAfterFeedback(reverse))
  {
    std::fputs("FollowJointTrajectory cancellation check failed\n", stderr);
    return 1;
  }
  std::cout << "CHECK-MOTION-CANCELED after_feedback=true\n";
  std::cout << "CHECK-ROS-MOTION\n";
  return 0;
}
}  // namespace

int main(int argc, char** argv)
{
  if (argc != 3)
  {
    std::fprintf(stderr, "usage: ros_motion PLAN_DATA_DIRECTORY CONTROLLER_PARAMS\n");
    return 2;
  }
  rclcpp::init(argc, argv);
  int result = 1;
  try
  {
    result = run(argv[1], argv[2]);
  }
  catch (const std::exception& error)
  {
    std::cerr << "Motion check failed: " << error.what() << '\n';
  }
  rclcpp::shutdown();
  return result;
}
