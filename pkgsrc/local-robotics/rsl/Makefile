# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
_RSL_REV=	6dc20bb7bf6e618d434c18530f9b076c32479cd5
DISTNAME=	RSL-${_RSL_REV}
PKGNAME=	rsl-1.3.0
CATEGORIES=	devel
MASTER_SITES=	-https://codeload.github.com/picknikrobotics/RSL/tar.gz/${_RSL_REV}
WRKSRC=		${WRKDIR}/RSL-${_RSL_REV}

HOMEPAGE=	https://github.com/picknikrobotics/RSL
COMMENT=	ROS support library with parameter validators and fixed-capacity types
LICENSE=	modified-bsd
PATCHDIR=	${.CURDIR}/patches
CMAKE_REQD+=	3.22
CMAKE_CONFIGURE_ARGS+=	-DRSL_PACKAGE_VERSION=${PKGVERSION_NOREV}
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_DISABLE_FIND_PACKAGE_Doxygen=TRUE

ROS_MODULES+=	.

.include "../../math/eigen3/buildlink3.mk"
.include "../../textproc/fmtlib/buildlink3.mk"
.include "../../local-robotics/rcl-interfaces/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../devel/tcb-span/buildlink3.mk"
.include "../../devel/tl-expected/buildlink3.mk"
.include "../ros2.mk"

.include "../../mk/bsd.pkg.mk"
