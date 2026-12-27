// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD (AI-assisted).
#include <pcl/filters/passthrough.h>
#include <pcl/filters/voxel_grid.h>
#include <pcl/point_cloud.h>
#include <pcl/point_types.h>

#include <algorithm>
#include <cmath>
#include <exception>
#include <iostream>
#include <limits>
#include <stdexcept>

namespace {
using Point = pcl::PointXYZ;
using Cloud = pcl::PointCloud<Point>;

Point point(float x, float y, float z)
{
    Point value;
    value.x = x;
    value.y = y;
    value.z = z;
    return value;
}

void require(bool condition, const char *message)
{
    if (!condition) {
        throw std::runtime_error(message);
    }
}
} // namespace

int main()
{
    try {
        auto input = pcl::make_shared<Cloud>();
        input->push_back(point(0.1f, 0.1f, 0.1f));
        input->push_back(point(0.3f, 0.3f, 0.3f));
        input->push_back(point(1.1f, 0.1f, 0.1f));
        input->push_back(point(1.3f, 0.3f, 0.3f));
        input->push_back(point(0.0f, 0.0f, 20.0f));
        input->push_back(point(std::numeric_limits<float>::quiet_NaN(), 0, 0));
        input->is_dense = false;

        pcl::PassThrough<Point> range;
        range.setInputCloud(input);
        range.setFilterFieldName("z");
        range.setFilterLimits(0.0f, 2.0f);
        auto bounded = pcl::make_shared<Cloud>();
        range.filter(*bounded);
        require(bounded->size() == 4, "range filter kept an invalid or distant point");

        pcl::VoxelGrid<Point> voxels;
        voxels.setInputCloud(bounded);
        voxels.setLeafSize(1.0f, 1.0f, 1.0f);
        Cloud filtered;
        voxels.filter(filtered);
        require(filtered.size() == 2, "voxel filter returned the wrong number of cells");
        std::sort(filtered.begin(), filtered.end(),
                  [](const Point &left, const Point &right) { return left.x < right.x; });
        for (std::size_t index = 0; index < filtered.size(); ++index) {
            require(std::abs(filtered[index].x - (0.2f + static_cast<float>(index))) < 1e-6f,
                    "voxel x centroid differs from the analytic result");
            require(std::abs(filtered[index].y - 0.2f) < 1e-6f,
                    "voxel y centroid differs from the analytic result");
            require(std::abs(filtered[index].z - 0.2f) < 1e-6f,
                    "voxel z centroid differs from the analytic result");
        }
        std::cout << "PASS mapping-pcl-filter\n";
        return 0;
    } catch (const std::exception &error) {
        std::cerr << "FAIL mapping-pcl-filter: " << error.what() << '\n';
        return 1;
    }
}
