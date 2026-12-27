# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	BehaviorTree.ROS2-0.3.0
PKGNAME=	behaviortree-ros2-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/BehaviorTree/BehaviorTree.ROS2/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/BehaviorTree/BehaviorTree.ROS2
COMMENT=	ROS 2 actions, services and execution server for BehaviorTree.CPP
LICENSE=	apache-2.0 AND mit

ROS_GENERATES_IDL=	yes
ROS_MODULES+=		btcpp_ros2_interfaces
ROS_MODULES+=		behaviortree_ros2

.include "../../devel/behaviortree-cpp/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../local-robotics/ament-index-cpp/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/generate-parameter-library/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"

.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
