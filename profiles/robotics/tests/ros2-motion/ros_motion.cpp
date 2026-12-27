// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <cmath>
#include <iostream>
#include <memory>

#include <pinocchio/algorithm/kinematics.hpp>
#include <pinocchio/algorithm/rnea.hpp>
#include <pinocchio/multibody/model.hpp>

#include <fcl/fcl.h>

namespace {

int fail(const char *message)
{
  std::cerr << "FAIL " << message << '\n';
  return 1;
}

} // namespace

int main()
{
  pinocchio::Model model;
  model.gravity.linear().setZero();
  const pinocchio::JointIndex slide = model.addJoint(
    0, pinocchio::JointModelPX(), pinocchio::SE3::Identity(), "slide");
  model.appendBodyToJoint(
    slide, pinocchio::Inertia::FromSphere(1.0, 0.25), pinocchio::SE3::Identity());

  pinocchio::Data data(model);
  Eigen::VectorXd q(1);
  Eigen::VectorXd v(1);
  Eigen::VectorXd a(1);
  q << 0.75;
  v << 0.0;
  a << 2.0;

  pinocchio::forwardKinematics(model, data, q);
  if (!(std::abs(data.oMi[slide].translation().x() - q[0]) <= 1e-12))
    return fail("Pinocchio prismatic forward kinematics");
  std::cout << "CHECK-KINEMATICS x=" << data.oMi[slide].translation().x() << '\n';

  const Eigen::VectorXd effort = pinocchio::rnea(model, data, q, v, a);
  if (effort.size() != 1 || !std::isfinite(effort[0]) || std::abs(effort[0] - 2.0) > 1e-10)
    return fail("Pinocchio unit-mass prismatic dynamics");
  std::cout << "CHECK-DYNAMICS effort=" << effort[0] << '\n';

  auto sphere_a = std::make_shared<fcl::Sphered>(0.5);
  auto sphere_b = std::make_shared<fcl::Sphered>(0.5);
  fcl::CollisionObjectd object_a(sphere_a);
  fcl::Transform3d transform = fcl::Transform3d::Identity();
  transform.translation().x() = 0.5;
  fcl::CollisionObjectd object_b(sphere_b, transform);
  fcl::CollisionRequestd request;
  fcl::CollisionResultd result;

  fcl::collide(&object_a, &object_b, request, result);
  if (!result.isCollision())
    return fail("FCL overlapping spheres");
  std::cout << "CHECK-FCL-COLLISION overlap=1\n";

  transform.translation().x() = 1.5;
  object_b.setTransform(transform);
  object_b.computeAABB();
  result.clear();
  fcl::collide(&object_a, &object_b, request, result);
  if (result.isCollision())
    return fail("FCL separated spheres");
  std::cout << "CHECK-FCL-SEPARATION separated=1\n";
  return 0;
}
