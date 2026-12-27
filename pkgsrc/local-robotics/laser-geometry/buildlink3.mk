# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	laser-geometry

.if !defined(LASER_GEOMETRY_BUILDLINK3_MK)
LASER_GEOMETRY_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.laser-geometry+=	laser-geometry-[0-9]*
BUILDLINK_PKGSRCDIR.laser-geometry?=	../../local-robotics/laser-geometry
BUILDLINK_CONTENTS_FILTER.laser-geometry=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-laser-geometry
