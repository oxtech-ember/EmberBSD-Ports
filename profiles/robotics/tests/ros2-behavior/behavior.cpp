// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <chrono>
#include <cstdio>
#include <memory>
#include <string>

#include <behaviortree_ros2/tree_execution_server.hpp>

using namespace std::chrono_literals;
using Action = BT::TreeExecutionServer::ExecuteTree;
using Status = btcpp_ros2_interfaces::msg::NodeStatus;
using Code = rclcpp_action::ResultCode;

class TestServer : public BT::TreeExecutionServer
{
public:
  TestServer() : TreeExecutionServer(rclcpp::NodeOptions())
  {
    executeRegistration();
  }

private:
  void registerNodesIntoFactory(BT::BehaviorTreeFactory &factory) override
  {
    factory.registerBehaviorTreeFromText(R"(
      <root BTCPP_format="4">
        <BehaviorTree ID="Pass"><AlwaysSuccess/></BehaviorTree>
        <BehaviorTree ID="Fail"><AlwaysFailure/></BehaviorTree>
      </root>)");
  }
};

static bool exercise()
{
  TestServer server;
  auto node = std::make_shared<rclcpp::Node>("tree_test");
  auto client = rclcpp_action::create_client<Action>(node, "bt_execution");
  rclcpp::executors::SingleThreadedExecutor executor;
  executor.add_node(server.node());
  executor.add_node(node);
  if (!client->wait_for_action_server(15s)) return false;
  auto run = [&](const char *tree, Code expected, uint8_t state) {
    Action::Goal goal;
    goal.target_tree = tree;
    auto pending = client->async_send_goal(goal);
    if (executor.spin_until_future_complete(pending, 15s) !=
        rclcpp::FutureReturnCode::SUCCESS) return false;
    auto handle = pending.get();
    if (!handle) return false;
    auto reply = client->async_get_result(handle);
    if (executor.spin_until_future_complete(reply, 15s) !=
        rclcpp::FutureReturnCode::SUCCESS) return false;
    auto result = reply.get();
    return result.code == expected && result.result &&
      result.result->node_status.status == state;
  };
  return run("Pass", Code::SUCCEEDED, Status::SUCCESS) &&
    run("Fail", Code::ABORTED, Status::FAILURE);
}

int main(int argc, char **argv)
{
  rclcpp::init(argc, argv);
  bool ok = exercise();
  rclcpp::shutdown();
  if (ok) std::puts("CHECK-ROS-BEHAVIOR");
  return ok ? 0 : 1;
}
