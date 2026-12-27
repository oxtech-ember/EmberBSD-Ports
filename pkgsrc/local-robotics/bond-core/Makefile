# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	bond_core-4.4.0
PKGNAME=	bond-core-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros/bond_core/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros/bond_core
COMMENT=	ROS 2 bond messages and C++ library
LICENSE=	modified-bsd AND mpl-1.1

ROS_GENERATES_IDL=	yes
ROS_MODULES+=	bond
ROS_MODULES+=	smclib
ROS_MODULES+=	bondcpp
ROS_LICENSE=	bond/LICENSE
TOOL_DEPENDS+=	pkg-config-[0-9]*:../../devel/pkg-config

post-install:
	${INSTALL_DATA} ${WRKSRC}/smclib/LICENSE ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/MPL-1.1

.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rosidl-defaults/buildlink3.mk"
.include "../../devel/libuuid/buildlink3.mk"
.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
