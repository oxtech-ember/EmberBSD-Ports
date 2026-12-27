# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	libyaml_vendor-1.8.1
PKGNAME=	libyaml-vendor-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros2/libyaml_vendor/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros2/libyaml_vendor
COMMENT=	CMake discovery of shared YAML for ROS 2
LICENSE=	apache-2.0 AND mit

ROS_MODULES+=	.

.include "../../local-robotics/ament-cmake/buildlink3.mk"
.include "../../textproc/libyaml/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
