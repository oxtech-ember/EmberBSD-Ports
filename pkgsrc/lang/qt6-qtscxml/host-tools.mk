# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
# Qt imports qscxmlc from the host when it configures the target module.
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && !defined(QT6_QTSCXML_HOST_TOOLS_MK)
QT6_QTSCXML_HOST_TOOLS_MK:=
.include "../../x11/qt6-qtbase/host-tools.mk"
TOOL_DEPENDS+=	qt6-qtscxml>=${QTVERSION}:../../lang/qt6-qtscxml
CMAKE_CONFIGURE_ARGS+=	-DQt6ScxmlTools_DIR:PATH=${TOOLBASE}/qt6/lib/cmake/Qt6ScxmlTools
.endif
