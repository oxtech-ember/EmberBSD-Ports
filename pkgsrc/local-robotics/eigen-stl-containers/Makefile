# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	eigen_stl_containers-1.1.0
PKGNAME=	eigen-stl-containers-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros/eigen_stl_containers/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros/eigen_stl_containers
COMMENT=	Eigen types for STL containers
LICENSE=	modified-bsd

ROS_MODULES+=	.

post-extract:
	${CP} ${FILESDIR}/LICENSE ${WRKSRC}/LICENSE

BUILDLINK_DEPMETHOD.eigen3=	full
.include "../../math/eigen3/buildlink3.mk"
.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
