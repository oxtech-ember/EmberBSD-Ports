$NetBSD$

Use the shared BehaviorTree.CPP library without the optional Groot monitor.
Stop and join the last action thread before the server releases its state.
Origin: EmberBSD contributors (AI-assisted).

--- behaviortree_ros2/src/tree_execution_server.cpp.orig
+++ behaviortree_ros2/src/tree_execution_server.cpp
@@ -11,6 +11,8 @@
 // COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR
 // OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
 
+#include <atomic>
+
 #ifdef _MSC_VER
 #pragma warning(push)
 #pragma warning(disable : 4244)
@@ -25,8 +27,6 @@
 #include "behaviortree_ros2/tree_execution_server.hpp"
 #include "behaviortree_ros2/bt_utils.hpp"
 
-#include "behaviortree_cpp/loggers/groot2_publisher.h"
-
 #include "btcpp_ros2_interfaces/srv/get_trees.hpp"
 
 namespace
@@ -43,6 +43,7 @@
 {
   rclcpp_action::Server<ExecuteTree>::SharedPtr action_server;
   std::thread action_thread;
+  std::atomic<bool> stopping{ false };
 
   std::shared_ptr<bt_server::ParamListener> param_listener;
   bt_server::Params params;
@@ -50,7 +51,6 @@
   rclcpp::Service<GetTrees>::SharedPtr get_trees_service;
 
   BT::BehaviorTreeFactory factory;
-  std::shared_ptr<BT::Groot2Publisher> groot_publisher;
 
   std::string tree_name;
   std::string payload;
@@ -105,7 +105,13 @@
 }
 
 TreeExecutionServer::~TreeExecutionServer()
-{}
+{
+  p_->stopping = true;
+  if(p_->action_thread.joinable())
+  {
+    p_->action_thread.join();
+  }
+}
 
 void TreeExecutionServer::executeRegistration()
 {
@@ -198,10 +204,6 @@
 
     // call user defined function after the tree has been created
     onTreeCreated(p_->tree);
-    p_->groot_publisher.reset();
-    p_->groot_publisher =
-        std::make_shared<BT::Groot2Publisher>(p_->tree, p_->params.groot2_port);
-
     // Loop until the tree is done or a cancel is requested
     const auto period =
         std::chrono::milliseconds(static_cast<int>(1000.0 / p_->params.tick_frequency));
@@ -225,7 +227,7 @@
       RCLCPP_WARN(kLogger, action_result->return_message.c_str());
     };
 
-    while(rclcpp::ok() && status == BT::NodeStatus::RUNNING)
+    while(rclcpp::ok() && !p_->stopping && status == BT::NodeStatus::RUNNING)
     {
       if(goal_handle->is_canceling())
       {
