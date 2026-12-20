# $NetBSD$
#
# A cross build runs the REPC compiler from the native package.

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && !defined(QT6_QTREMOTEOBJECTS_HOST_TOOLS_MK)
QT6_QTREMOTEOBJECTS_HOST_TOOLS_MK:=
.include "../../x11/qt6-qtbase/host-tools.mk"
TOOL_DEPENDS+=	qt6-qtremoteobjects>=6.12.1:../../net/qt6-qtremoteobjects
CMAKE_CONFIGURE_ARGS+=	-DQt6RemoteObjectsTools_DIR:PATH=${TOOLBASE}/qt6/lib/cmake/Qt6RemoteObjectsTools
.endif
