// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD (AI-assisted).
#include <gtsam/geometry/Pose2.h>
#include <gtsam/nonlinear/LevenbergMarquardtOptimizer.h>
#include <gtsam/slam/BetweenFactor.h>
#include <gtsam/slam/PriorFactor.h>

#include <cmath>
#include <exception>
#include <iostream>
#include <stdexcept>

int main()
{
    try {
        using namespace gtsam;
        const auto noise = noiseModel::Isotropic::Sigma(3, 0.1);
        NonlinearFactorGraph graph;
        graph.emplace_shared<PriorFactor<Pose2>>(0, Pose2(0, 0, 0), noise);
        graph.emplace_shared<BetweenFactor<Pose2>>(0, 1, Pose2(1, 0, 0), noise);
        graph.emplace_shared<BetweenFactor<Pose2>>(1, 2,
                                                   Pose2(0, 1, std::acos(-1.0) / 2), noise);

        Values initial;
        initial.insert(0, Pose2(0.05, -0.04, 0.02));
        initial.insert(1, Pose2(1.12, 0.08, -0.03));
        initial.insert(2, Pose2(1.10, 1.06, 1.54));

        LevenbergMarquardtParams params;
        params.setMaxIterations(100);
        params.setRelativeErrorTol(1e-12);
        params.setAbsoluteErrorTol(1e-12);
        const Values result = LevenbergMarquardtOptimizer(graph, initial, params).optimize();
        const Pose2 expected[] = {
            Pose2(0, 0, 0),
            Pose2(1, 0, 0),
            Pose2(1, 1, std::acos(-1.0) / 2),
        };
        for (Key key = 0; key < 3; ++key) {
            const Pose2 actual = result.at<Pose2>(key);
            if (std::abs(actual.x() - expected[key].x()) > 1e-7 ||
                std::abs(actual.y() - expected[key].y()) > 1e-7 ||
                std::abs(actual.theta() - expected[key].theta()) > 1e-7) {
                throw std::runtime_error("optimized pose differs from the known path");
            }
        }
        if (graph.error(result) > 1e-12) {
            throw std::runtime_error("optimized graph residual is too large");
        }
        std::cout << "PASS mapping-pose2\n";
        return 0;
    } catch (const std::exception &error) {
        std::cerr << "FAIL mapping-pose2: " << error.what() << '\n';
        return 1;
    }
}
