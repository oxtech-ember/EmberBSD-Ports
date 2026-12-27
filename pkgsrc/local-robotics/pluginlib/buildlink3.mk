# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	pluginlib

.if !defined(PLUGINLIB_BUILDLINK3_MK)
PLUGINLIB_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.pluginlib+=	pluginlib-[0-9]*
BUILDLINK_PKGSRCDIR.pluginlib?=	../../local-robotics/pluginlib
BUILDLINK_CONTENTS_FILTER.pluginlib=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/class-loader/buildlink3.mk"
.include "../../local-robotics/ament-index-cpp/buildlink3.mk"
.include "../../textproc/tinyxml2/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-pluginlib
