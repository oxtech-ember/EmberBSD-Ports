# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	class-loader

.if !defined(CLASS_LOADER_BUILDLINK3_MK)
CLASS_LOADER_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.class-loader+=	class-loader-[0-9]*
BUILDLINK_PKGSRCDIR.class-loader?=	../../local-robotics/class-loader
BUILDLINK_CONTENTS_FILTER.class-loader=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/rcpputils/buildlink3.mk"
.include "../../net/console_bridge/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-class-loader
