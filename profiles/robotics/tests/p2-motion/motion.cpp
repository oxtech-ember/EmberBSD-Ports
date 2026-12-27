// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors, based on the P2 motion integration check.
#include <cstdio>

#include <Eigen/Core>
#include <kdl/frames.hpp>
#include <ompl/base/spaces/RealVectorStateSpace.h>
#include <osqp/osqp.h>
#include <ruckig/ruckig.hpp>

int main()
{
  Eigen::Vector3d vector(1, 2, 2);
  KDL::Vector kdl_vector(1, 2, 2);
  ompl::base::RealVectorStateSpace space(3);
  ruckig::Ruckig<1> generator(0.01);
  ruckig::InputParameter<1> input;
  ruckig::OutputParameter<1> output;
  input.target_position = {1};
  input.max_velocity = {1};
  input.max_acceleration = {1};
  input.max_jerk = {1};

  if (kdl_vector.Norm() != vector.norm() || space.getDimension() != 3 ||
      !osqp_version() ||
      generator.update(input, output) != ruckig::Result::Working ||
      output.new_position[0] <= 0) {
    return 1;
  }
  std::puts("CHECK-MOTION Eigen KDL OMPL OSQP Ruckig");
  return 0;
}
