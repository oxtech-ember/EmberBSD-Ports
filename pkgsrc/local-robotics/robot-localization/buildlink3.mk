# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	robot-localization

.if !defined(ROBOT_LOCALIZATION_BUILDLINK3_MK)
ROBOT_LOCALIZATION_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.robot-localization+=	robot-localization-[0-9]*
BUILDLINK_PKGSRCDIR.robot-localization?=	../../local-robotics/robot-localization
BUILDLINK_CONTENTS_FILTER.robot-localization=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/angles/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/diagnostic-updater/buildlink3.mk"
.include "../../local-robotics/geographic-msgs/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../devel/boost-headers/buildlink3.mk"
.include "../../geography/geographiclib/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../textproc/yaml-cpp/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-robot-localization
