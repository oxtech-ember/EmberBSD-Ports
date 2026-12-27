# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	eigen-stl-containers

.if !defined(EIGEN_STL_CONTAINERS_BUILDLINK3_MK)
EIGEN_STL_CONTAINERS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.eigen-stl-containers+=	eigen-stl-containers-[0-9]*
BUILDLINK_PKGSRCDIR.eigen-stl-containers?=	../../local-robotics/eigen-stl-containers
BUILDLINK_CONTENTS_FILTER.eigen-stl-containers=	${EGREP} '^(include|lib|share)/'
.include "../../math/eigen3/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-eigen-stl-containers
