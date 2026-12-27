// SPDX-License-Identifier: BSD-2-Clause
// Origin: EmberBSD contributors (AI-assisted).
#include <cmath>
#include <rclcpp_components/component_manager.hpp>
#include <tf2_msgs/msg/tf_message.hpp>
#include <apriltag/apriltag.h>
#include <apriltag/tag36h11.h>
#include <rclcpp/rclcpp.hpp>
#include <sensor_msgs/msg/camera_info.hpp>
#include <sensor_msgs/msg/image.hpp>
#include <apriltag_msgs/msg/april_tag_detection_array.hpp>

#include <chrono>
#include <cstdint>
#include <future>
#include <memory>
#include <string>
#include <stdexcept>
#include <vector>

using namespace std::chrono_literals;

class SyntheticTagGraphTest final : public rclcpp::Node {
public:
    SyntheticTagGraphTest() : Node("synthetic_tag_graph_test") {
        image_pub_ = create_publisher<sensor_msgs::msg::Image>(
            "/apriltag/image_rect", rclcpp::QoS(10));
        camera_pub_ = create_publisher<sensor_msgs::msg::CameraInfo>(
            "/apriltag/camera_info", rclcpp::QoS(10));
        detection_sub_ = create_subscription<apriltag_msgs::msg::AprilTagDetectionArray>(
            "/apriltag/detections", rclcpp::QoS(10),
            [this](apriltag_msgs::msg::AprilTagDetectionArray::ConstSharedPtr msg) {
                for (const auto &detection : msg->detections) {
                    if (detection.family == "tag36h11" && detection.id == 0) {
                        detected_ = true;
                        check_result();
                        return;
                    }
                }
            });

        transforms_ = create_subscription<tf2_msgs::msg::TFMessage>(
            "/tf", rclcpp::QoS(10), [this](tf2_msgs::msg::TFMessage::ConstSharedPtr msg) {
                for (const auto &tf : msg->transforms) {
                    if (tf.header.frame_id != "camera_optical_frame" || tf.child_frame_id != "tag36h11:0")
                        continue;
                    // A 16 cm tag spans 8 cells of 12 pixels at a focal length of 500 pixels.
                    const auto &p = tf.transform.translation;
                    located_ = std::abs(p.z - 0.16 * 500 / 96) < 0.05 &&
                               std::hypot(p.x, p.y) < 0.02;
                    check_result();
                }
            });

        tag36h11_ = tag36h11_create();
        tag_image_ = apriltag_to_image(tag36h11_, 0);
        if (tag_image_ == nullptr) {
            throw std::runtime_error("apriltag_to_image returned null");
        }
        image_ = make_image();
        camera_info_ = make_camera_info();
        timer_ = create_wall_timer(200ms, [this]() { publish_frame(); });
    }

    ~SyntheticTagGraphTest() override {
        if (tag_image_ != nullptr) {
            image_u8_destroy(tag_image_);
        }
        if (tag36h11_ != nullptr) {
            tag36h11_destroy(tag36h11_);
        }
    }

    std::future<bool> result() { return result_.get_future(); }

private:
    static constexpr uint32_t kWidth = 640;
    static constexpr uint32_t kHeight = 480;
    static constexpr uint32_t kScale = 12;

    sensor_msgs::msg::Image make_image() const {
        sensor_msgs::msg::Image msg;
        msg.header.frame_id = "camera_optical_frame";
        msg.height = kHeight;
        msg.width = kWidth;
        msg.encoding = "mono8";
        msg.is_bigendian = 0;
        msg.step = kWidth;
        msg.data.assign(static_cast<size_t>(kWidth) * kHeight, 255);

        const uint32_t draw_width = static_cast<uint32_t>(tag_image_->width) * kScale;
        const uint32_t draw_height = static_cast<uint32_t>(tag_image_->height) * kScale;
        const uint32_t left = (kWidth - draw_width) / 2;
        const uint32_t top = (kHeight - draw_height) / 2;
        for (uint32_t y = 0; y < static_cast<uint32_t>(tag_image_->height); ++y) {
            for (uint32_t x = 0; x < static_cast<uint32_t>(tag_image_->width); ++x) {
                const uint8_t pixel = tag_image_->buf[y * tag_image_->stride + x];
                for (uint32_t dy = 0; dy < kScale; ++dy) {
                    for (uint32_t dx = 0; dx < kScale; ++dx) {
                        msg.data[(top + y * kScale + dy) * kWidth + left + x * kScale + dx] = pixel;
                    }
                }
            }
        }
        return msg;
    }

    sensor_msgs::msg::CameraInfo make_camera_info() const {
        sensor_msgs::msg::CameraInfo msg;
        msg.header.frame_id = "camera_optical_frame";
        msg.width = kWidth;
        msg.height = kHeight;
        msg.k = {500.0, 0.0, 320.0, 0.0, 500.0, 240.0, 0.0, 0.0, 1.0};
        msg.p = {500.0, 0.0, 320.0, 0.0, 0.0, 500.0, 240.0, 0.0, 0.0, 0.0, 1.0, 0.0};
        return msg;
    }

    void publish_frame() {
        const auto stamp = now();
        image_.header.stamp = stamp;
        camera_info_.header.stamp = stamp;
        image_pub_->publish(image_);
        camera_pub_->publish(camera_info_);
    }

    rclcpp::Publisher<sensor_msgs::msg::Image>::SharedPtr image_pub_;
    rclcpp::Publisher<sensor_msgs::msg::CameraInfo>::SharedPtr camera_pub_;
    rclcpp::Subscription<apriltag_msgs::msg::AprilTagDetectionArray>::SharedPtr detection_sub_;
    rclcpp::TimerBase::SharedPtr timer_;
    apriltag_family_t *tag36h11_{nullptr};
    image_u8_t *tag_image_{nullptr};
    sensor_msgs::msg::Image image_;
    sensor_msgs::msg::CameraInfo camera_info_;
    rclcpp::Subscription<tf2_msgs::msg::TFMessage>::SharedPtr transforms_;
    bool located_{false};
    bool detected_{false};
    std::promise<bool> result_;

    void check_result() {
        if (located_ && detected_ && !timer_->is_canceled()) {
            timer_->cancel();
            result_.set_value(true);
        }
    }
};

static bool check() {
    auto executor = std::make_shared<rclcpp::executors::SingleThreadedExecutor>();
    rclcpp_components::ComponentManager manager(executor);
    auto resources = manager.get_component_resources("apriltag_ros");
    for (const auto &resource : resources) {
        if (resource.first != "AprilTagNode") continue;
        auto factory = manager.create_component_factory(resource);
        if (!factory) return false;
        rclcpp::NodeOptions options;
        options.arguments({"--ros-args", "-r", "__ns:=/apriltag", "-p", "size:=0.16"});
        auto instance = factory->create_node_instance(options);
        auto test = std::make_shared<SyntheticTagGraphTest>();
        auto future = test->result();
        executor->add_node(instance.get_node_base_interface());
        executor->add_node(test);
        const auto status = executor->spin_until_future_complete(future, 60s);
        executor->remove_node(test);
        executor->remove_node(instance.get_node_base_interface());
        return status == rclcpp::FutureReturnCode::SUCCESS && future.get();
    }
    return false;
}

int main(int argc, char **argv) {
    rclcpp::init(argc, argv);
    bool ok = check();
    rclcpp::shutdown();
    return ok ? 0 : 1;
}
