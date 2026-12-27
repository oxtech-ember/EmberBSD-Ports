# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	image-geometry

.if !defined(IMAGE_GEOMETRY_BUILDLINK3_MK)
IMAGE_GEOMETRY_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.image-geometry+=	image-geometry-[0-9]*
BUILDLINK_PKGSRCDIR.image-geometry?=	../../local-robotics/image-geometry
BUILDLINK_CONTENTS_FILTER.image-geometry=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../graphics/opencv/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-image-geometry
