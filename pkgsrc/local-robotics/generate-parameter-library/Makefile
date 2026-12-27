# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	generate_parameter_library-1.5.0
PKGNAME=	generate-parameter-library-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-tooling/generate_parameter_library/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-tooling/generate_parameter_library
COMMENT=	CMake macros and Python CLI for generated C++ ROS parameter libraries
LICENSE=	modified-bsd

ROS_MODULES+=	generate_parameter_library
ROS_MODULES+=	generate_parameter_library_runtime_cpp
ROS_PYTHON_MODULES+=	generate_parameter_library_py

.include "../../devel/tcb-span/buildlink3.mk"
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../local-robotics/rcl-interfaces/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rsl/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../devel/tl-expected/buildlink3.mk"
.include "../ros2.mk"

.include "../../mk/bsd.pkg.mk"
