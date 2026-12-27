# SPDX-License-Identifier: BSD-2-Clause
BUILDLINK_TREE+=	console_bridge
.if !defined(CONSOLE_BRIDGE_BUILDLINK3_MK)
CONSOLE_BRIDGE_BUILDLINK3_MK:=
BUILDLINK_API_DEPENDS.console_bridge+=	console_bridge>=1.0.2
BUILDLINK_ABI_DEPENDS.console_bridge+=	console_bridge>=1.0.2
BUILDLINK_PKGSRCDIR.console_bridge?=	../../net/console_bridge
BUILDLINK_FILES.console_bridge+=	lib/console_bridge/cmake/*.cmake
.endif
BUILDLINK_TREE+=	-console_bridge
