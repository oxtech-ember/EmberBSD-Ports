// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD (AI-assisted).
#include <rtabmap/core/CameraModel.h>
#include <rtabmap/core/Memory.h>
#include <rtabmap/core/Rtabmap.h>
#include <rtabmap/core/SensorData.h>

#include <opencv2/core.hpp>

#include <cmath>
#include <cstdio>
#include <exception>
#include <iostream>
#include <stdexcept>
#include <stdlib.h>
#include <string>
#include <unistd.h>
#include <vector>

namespace {
void require(bool condition, const char *message)
{
    if (!condition) {
        throw std::runtime_error(message);
    }
}

rtabmap::SensorData observation()
{
    cv::Mat image(48, 64, CV_8UC3, cv::Scalar(20, 40, 60));
    cv::Mat depth(48, 64, CV_16UC1, cv::Scalar(2000));
    rtabmap::CameraModel camera(60, 60, 32, 24,
                                rtabmap::Transform::getIdentity(), 0, image.size());
    rtabmap::SensorData data(image, depth, camera, 1, 1.0);
    std::vector<cv::KeyPoint> keypoints;
    std::vector<cv::Point3f> points;
    cv::Mat descriptors(24, 32, CV_8UC1);
    for (int row = 0; row < descriptors.rows; ++row) {
        const int u = 8 + (row % 6) * 9;
        const int v = 6 + (row / 6) * 9;
        const float z = 2.0f;
        keypoints.emplace_back(static_cast<float>(u), static_cast<float>(v), 5.0f);
        points.emplace_back((u - 32) * z / 60.0f, (v - 24) * z / 60.0f, z);
        depth.at<unsigned short>(v, u) = 2000;
        for (int column = 0; column < descriptors.cols; ++column) {
            descriptors.at<unsigned char>(row, column) =
                static_cast<unsigned char>((row * 37 + column * 19) & 0xff);
        }
    }
    data.setFeatures(keypoints, points, descriptors);
    return data;
}

std::string database_path()
{
    char pattern[] = "/tmp/emberbsd-mapping-XXXXXX";
    require(mkdtemp(pattern) != nullptr, "cannot create a temporary database directory");
    return std::string(pattern) + "/map.db";
}

void remove_database(const std::string &database)
{
    if (database.empty()) {
        return;
    }
    std::remove(database.c_str());
    std::remove((database + "-journal").c_str());
    std::remove((database + "-wal").c_str());
    std::remove((database + "-shm").c_str());
    const std::size_t slash = database.find_last_of('/');
    if (slash != std::string::npos) {
        const std::string directory = database.substr(0, slash);
        rmdir(directory.c_str());
    }
}
} // namespace

int main()
{
    std::string database;
    try {
        database = database_path();
        rtabmap::ParametersMap parameters = {
            {"Mem/IncrementalMemory", "true"},
            {"Mem/STMSize", "1"},
            {"RGBD/Enabled", "true"},
            {"Reg/Strategy", "0"},
            {"Optimizer/Strategy", "2"},
            {"Mem/ImageCompressionFormat", ".jpg"},
        };
        rtabmap::Rtabmap writer;
        writer.init(parameters, database, false);
        require(writer.process(observation(), rtabmap::Transform::getIdentity()),
                "RTAB-Map rejected the analytic observation");
        writer.close(true);

        parameters["Mem/IncrementalMemory"] = "false";
        parameters["Mem/InitWMWithAllNodes"] = "true";
        parameters["Mem/LocalizationReadOnly"] = "true";
        rtabmap::Rtabmap reader;
        reader.init(parameters, database, false);
        auto stored = reader.getMemory()->getNodeData(1, true, false, false, false);
        stored.uncompressData();
        require(!stored.imageRaw().empty(), "stored image did not reopen");
        require(stored.depthRaw().type() == CV_16UC1, "stored depth type changed");
        require(stored.depthRaw().at<unsigned short>(0, 0) == 2000,
                "stored metric depth changed");
        reader.close(false);

        remove_database(database);
        std::cout << "PASS mapping-rtabmap-map\n";
        return 0;
    } catch (const std::exception &error) {
        if (!database.empty()) {
            remove_database(database);
        }
        std::cerr << "FAIL mapping-rtabmap-map: " << error.what() << '\n';
        return 1;
    }
}
