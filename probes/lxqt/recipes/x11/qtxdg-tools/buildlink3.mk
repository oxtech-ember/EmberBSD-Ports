BUILDLINK_TREE+=	qtxdg-tools

.if !defined(QTXDG_TOOLS_BUILDLINK3_MK)
QTXDG_TOOLS_BUILDLINK3_MK:=

BUILDLINK_API_DEPENDS.qtxdg-tools+=	qtxdg-tools>=4.5.0
BUILDLINK_PKGSRCDIR.qtxdg-tools?=	../../x11/qtxdg-tools
BUILDLINK_FILES.qtxdg-tools+=	bin/qtxdg-mat share/cmake/qtxdg-tools/*.cmake
.endif # QTXDG_TOOLS_BUILDLINK3_MK

BUILDLINK_TREE+=	-qtxdg-tools
