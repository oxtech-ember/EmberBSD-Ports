# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD (AI-assisted). Cross builds take moc, rcc and their CMake
# packages from the native qt6-qtbase package (option host-tools) in TOOLBASE.
.if !defined(QT6_QTBASE_HOST_TOOLS_MK)
QT6_QTBASE_HOST_TOOLS_MK:=
.include "../../meta-pkgs/qt6/version.mk"
.include "package-revisions.mk"
.if ${QTVERSION} != ${QT_CURRENT_VERSION}
PKG_FAIL_REASON+= "The Qt host tools require QTVERSION=${QT_CURRENT_VERSION}"
.endif
_QTBASE_HOST_TOOLS_REVISION= ${QTBASE_NATIVE_REVISION}
.if ${NATIVE_OPSYS:U${OPSYS}} == "Darwin"
_QTBASE_HOST_TOOLS_REVISION= ${QTBASE_NATIVE_DARWIN_REVISION}
.endif
TOOL_DEPENDS+=	qt6-qtbase>=${QTVERSION}nb${_QTBASE_HOST_TOOLS_REVISION}:../../x11/qt6-qtbase
QT_HOST_PATH=	${TOOLBASE}/qt6
CMAKE_CONFIGURE_ARGS+=	-DQT_HOST_PATH:PATH=${QT_HOST_PATH}
.endif
