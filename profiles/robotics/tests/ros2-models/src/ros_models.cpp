// SPDX-License-Identifier: BSD-2-Clause
#include <cmath>
#include <exception>
#include <iostream>
#include <memory>
#include <string>

#include <Eigen/Core>
#include <btBulletCollisionCommon.h>
#include <geometric_shapes/bodies.h>
#include <geometric_shapes/mesh_operations.h>
#include <eigen_stl_containers/eigen_stl_containers.h>
#include <octomap_msgs/msg/octomap.hpp>
#include <random_numbers/random_numbers.h>
#include <resource_retriever/retriever.hpp>
#include <srdfdom/model.h>
#include <urdf/model.hpp>
#include <octomap/OcTree.h>
#include <octomap_msgs/conversions.h>

namespace
{
std::string load_text(resource_retriever::Retriever & retriever, const std::string & uri)
{
  const auto resource = retriever.get_shared(uri);
  return std::string(resource->data.begin(), resource->data.end());
}

bool check(bool condition, const char * message)
{
  if (!condition) {
    std::cerr << "FAIL: " << message << '\n';
  }
  return condition;
}
}  // namespace

int main(int argc, char ** argv)
{
  if (argc != 3) {
    std::cerr << "usage: ros_models file:///path/minimal.urdf file:///path/minimal.srdf\n";
    return 2;
  }

  try {
    resource_retriever::Retriever retriever;
    const std::string urdf_xml = load_text(retriever, argv[1]);
    const std::string srdf_xml = load_text(retriever, argv[2]);

    urdf::Model urdf_model;
    if (!check(urdf_model.initString(urdf_xml), "URDF parses")) {
      return 1;
    }
    srdf::Model semantic_model;
    if (!check(semantic_model.initString(urdf_model, srdf_xml), "SRDF parses against URDF")) {
      return 1;
    }
    bool has_arm = false;
    for (const auto & group : semantic_model.getGroups()) {
      if (group.name_ == "arm" && group.joints_.size() == 1 && group.joints_[0] == "joint1") {
        has_arm = true;
      }
    }
    if (!check(has_arm, "SRDF arm group contains joint1")) {
      return 1;
    }
    std::cout << "model=ros_models_demo group=arm joints=1\n";

    random_numbers::RandomNumberGenerator rng(17U);
    for (int i = 0; i != 64; ++i) {
      const int sample = rng.uniformInteger(2, 7);
      if (!check(sample >= 2 && sample <= 7, "integer sample stays in inclusive range")) {
        return 1;
      }
      const double real = rng.uniformReal(-0.5, 0.5);
      if (!check(real >= -0.5 && real < 0.5, "real sample stays in half-open range")) {
        return 1;
      }
    }
    EigenSTL::vector_Vector3d points{
      {0, 0, 0}, {1, 0, 0}, {0, 1, 0}, {0, 0, 1}
    };
    std::unique_ptr<shapes::Mesh> mesh(shapes::createMeshFromVertices(
      points, {0, 2, 1, 0, 1, 3, 1, 2, 3, 2, 0, 3}));
    if (!mesh) return 1;
    bodies::ConvexMesh hull(mesh.get());
    if (!check(hull.containsPoint(Eigen::Vector3d(0.1, 0.1, 0.1)) &&
        !hull.containsPoint(Eigen::Vector3d(1, 1, 1)), "tetrahedron containment")) {
      return 1;
    }
    btSphereShape sphere(0.5);
    btVector3 lower, upper;
    sphere.getAabb(btTransform::getIdentity(), lower, upper);
    if (!check(lower.x() == -0.5 && upper.x() == 0.5, "Bullet sphere bounds")) {
      return 1;
    }

    octomap::OcTree tree(0.1);
    tree.updateNode(octomap::point3d(0.1f, 0.2f, 0.3f), true);
    octomap_msgs::msg::Octomap message;
    if (!check(octomap_msgs::fullMapToMsg(tree, message), "OctoMap serializes to message")) {
      return 1;
    }
    std::unique_ptr<octomap::AbstractOcTree> decoded(octomap_msgs::fullMsgToMap(message));
    auto * decoded_tree = dynamic_cast<octomap::OcTree *>(decoded.get());
    if (!check(decoded_tree != nullptr && decoded_tree->getNumLeafNodes() != 0,
        "OctoMap message restores a non-empty tree")) {
      return 1;
    }
    std::cout << "octomap=tree-round-trip\n";
  } catch (const std::exception & error) {
    std::cerr << "FAIL: " << error.what() << '\n';
    return 1;
  }
  return 0;
}
