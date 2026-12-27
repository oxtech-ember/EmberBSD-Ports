# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	rcl-10.4.7
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/rcl/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/rcl
COMMENT=	ROS 2 C client, parameter parser, actions and lifecycle
LICENSE=	apache-2.0

ROS_MODULES+=	rcl_yaml_param_parser
ROS_MODULES+=	rcl
ROS_MODULES+=	rcl_action
ROS_MODULES+=	rcl_lifecycle

.include "../../local-robotics/rcl-interfaces/buildlink3.mk"
.include "../../local-robotics/rcl-logging/buildlink3.mk"
.include "../../local-robotics/rmw-implementation/buildlink3.mk"
.include "../../local-robotics/libyaml-vendor/buildlink3.mk"
CMAKE_CONFIGURE_ARGS+=	-DRCL_LOGGING_IMPLEMENTATION=rcl_logging_noop
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
