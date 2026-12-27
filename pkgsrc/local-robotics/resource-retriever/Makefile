# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	resource_retriever-3.10.2
PKGNAME=	resource-retriever-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros/resource_retriever/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros/resource_retriever
COMMENT=	ROS 2 resource loader for package paths and URIs
LICENSE=	uboot-BSD-3-Clause-Clear

ROS_LICENSE=	LICENSE
ROS_MODULES+=	resource_retriever

.include "../../local-robotics/ament-index-cpp/buildlink3.mk"
.include "../../www/curl/buildlink3.mk"
.include "../../local-robotics/ament-cmake-ros-core/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
