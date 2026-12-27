# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	geometric-shapes

.if !defined(GEOMETRIC_SHAPES_BUILDLINK3_MK)
GEOMETRIC_SHAPES_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.geometric-shapes+=	geometric-shapes-[0-9]*
BUILDLINK_PKGSRCDIR.geometric-shapes?=	../../local-robotics/geometric-shapes
BUILDLINK_CONTENTS_FILTER.geometric-shapes=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/eigen3-cmake-module/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../net/console_bridge/buildlink3.mk"
.include "../../local-robotics/eigen-stl-containers/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/random-numbers/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/resource-retriever/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-geometric-shapes
