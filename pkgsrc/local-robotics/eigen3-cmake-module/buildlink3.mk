# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	eigen3-cmake-module

.if !defined(EIGEN3_CMAKE_MODULE_BUILDLINK3_MK)
EIGEN3_CMAKE_MODULE_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.eigen3-cmake-module+=	eigen3-cmake-module-[0-9]*
BUILDLINK_PKGSRCDIR.eigen3-cmake-module?=	../../local-robotics/eigen3-cmake-module
BUILDLINK_CONTENTS_FILTER.eigen3-cmake-module=	${EGREP} '^(include|lib|share)/'
.endif

BUILDLINK_TREE+=	-eigen3-cmake-module
