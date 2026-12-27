# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	control_toolbox-6.6.0
PKGNAME=	control-toolbox-${DISTNAME:C/^.*-//}
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/ros-controls/control_toolbox/tar.gz/refs/tags/${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/ros-controls/control_toolbox
COMMENT=	Feedback control and rate limiters for ROS 2
LICENSE=	apache-2.0 AND modified-bsd

ROS_MODULES+=	control_toolbox

post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE.BSD-3-clause ${DESTDIR}${PREFIX}/share/licenses/${PKGBASE}/

.include "../../local-robotics/ros2-control-cmake/buildlink3.mk"
.include "../../local-robotics/backward-ros/buildlink3.mk"
.include "../../local-robotics/control-msgs/buildlink3.mk"
.include "../../local-robotics/realtime-tools/buildlink3.mk"
.include "../../local-robotics/ros-filters/buildlink3.mk"
.include "../../local-robotics/generate-parameter-library/buildlink3.mk"
.include "../../local-robotics/rsl/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../devel/tl-expected/buildlink3.mk"

.include "../ros2.mk"
.include "../../mk/bsd.pkg.mk"
