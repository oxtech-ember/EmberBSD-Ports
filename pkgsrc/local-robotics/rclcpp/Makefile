# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rclcpp-32.0.8
PKGREVISION=	1
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rclcpp/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rclcpp
COMMENT=	ROS 2 C++ client and executors
LICENSE=	apache-2.0

ROS_MODULES+=	rclcpp
ROS_MODULES+=	rclcpp_action
ROS_MODULES+=	rclcpp_lifecycle
ROS_MODULES+=	rclcpp_components

.include "../../local-robotics/libstatistics-collector/buildlink3.mk"
.include "../../local-robotics/class-loader/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
