# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	control-toolbox

.if !defined(CONTROL_TOOLBOX_BUILDLINK3_MK)
CONTROL_TOOLBOX_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.control-toolbox+=	control-toolbox-[0-9]*
BUILDLINK_PKGSRCDIR.control-toolbox?=	../../local-robotics/control-toolbox
BUILDLINK_CONTENTS_FILTER.control-toolbox=	${EGREP} '^(include|lib|share)/'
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
.endif

BUILDLINK_TREE+=	-control-toolbox
