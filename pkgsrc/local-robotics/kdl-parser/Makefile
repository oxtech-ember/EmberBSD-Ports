# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	kdl_parser-3.0.1
PKGNAME=	kdl-parser-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros/kdl_parser/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros/kdl_parser
COMMENT=	Construct a KDL kinematic tree from URDF
LICENSE=	modified-bsd

ROS_MODULES+=	.

.include "../../local-robotics/urdf/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../devel/orocos-kdl/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
