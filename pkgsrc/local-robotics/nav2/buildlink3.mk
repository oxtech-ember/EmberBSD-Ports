# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
BUILDLINK_TREE+=	nav2

.if !defined(NAV2_BUILDLINK3_MK)
NAV2_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.nav2+=	nav2-[0-9]*
BUILDLINK_PKGSRCDIR.nav2?=	../../local-robotics/nav2
BUILDLINK_CONTENTS_FILTER.nav2=	${EGREP} '^(include|lib|share)/'
.include "../../local-robotics/angles/buildlink3.mk"
.include "../../local-robotics/common-interfaces/buildlink3.mk"
.include "../../local-robotics/diagnostic-updater/buildlink3.mk"
.include "../../local-robotics/backward-ros/buildlink3.mk"
.include "../../local-robotics/geographic-msgs/buildlink3.mk"
.include "../../local-robotics/bond-core/buildlink3.mk"
.include "../../local-robotics/navigation-msgs/buildlink3.mk"
.include "../../local-robotics/laser-geometry/buildlink3.mk"
.include "../../local-robotics/message-filters/buildlink3.mk"
.include "../../local-robotics/pluginlib/buildlink3.mk"
.include "../../local-robotics/point-cloud-transport/buildlink3.mk"
.include "../../local-robotics/rclcpp/buildlink3.mk"
.include "../../local-robotics/rcl-interfaces/buildlink3.mk"
.include "../../local-robotics/tf2/buildlink3.mk"
.include "../../devel/behaviortree-cpp/buildlink3.mk"
.include "../../math/eigen3/buildlink3.mk"
.include "../../graphics/GraphicsMagick/buildlink3.mk"
.include "../../devel/libuuid/buildlink3.mk"
.include "../../textproc/yaml-cpp/buildlink3.mk"
.endif

BUILDLINK_TREE+=	-nav2
