# $NetBSD: Makefile,v 1.37 2026/09/02 19:03:13 wiz Exp $

DISTNAME=	qtdeclarative-everywhere-src-${QTVERSION}
PKGNAME=	qt6-qtdeclarative-${QTVERSION}
PKGREVISION=	8
COMMENT=	Qt6 module for the QML language
CATEGORIES=	lang x11

LICENSE=	gnu-lgpl-v3 OR gnu-gpl-v2 OR gnu-gpl-v3

.include "../../x11/qt6-qtbase/Makefile.common"

.if ${OPSYS} == "Darwin" && ${USE_CROSS_COMPILE:Uno:tl} != "yes"
PKGREVISION=	9
CMAKE_CONFIGURE_ARGS+=	-DPKGSRC_QTTEST_INCLUDE_DIR:PATH=${QTPREFIX}/include
.endif

PKG_OPTIONS_VAR= PKG_OPTIONS.qt6-qtdeclarative
.if ${OPSYS} == "NetBSD" && ${USE_CROSS_COMPILE:Uno:tl} == "yes"
PKG_SUPPORTED_OPTIONS+= minimal-runtime
.include "../../mk/bsd.options.mk"
.endif
PLIST_VARS+= languageserver
.if empty(PKG_OPTIONS:Mminimal-runtime)
PLIST.languageserver= yes
.else
CMAKE_CONFIGURE_ARGS+= -DCMAKE_DISABLE_FIND_PACKAGE_Qt6LanguageServerPrivate=TRUE
.endif


.include "host-tools.mk"

.if ${OPSYS} == "Darwin"
TOOL_DEPENDS+=	ldid>=2.1.5.7:../../devel/ldid
# The replacement stage retains the package prefix and isolates its payload.
CMAKE_CONFIGURE_ARGS+=	-DEMBERBSD_LDID:FILEPATH=${EMBERBSD_NATIVE_STAGE_ROOT:U}${PREFIX}/bin/ldid
.endif

PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6LabsAnimation.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6LabsFolderListModel.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6LabsQmlModels.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6LabsSettings.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6LabsSharedImage.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6LabsWavefrontMesh.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6Qml.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6QmlCore.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6QmlLocalStorage.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6QmlModels.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6QmlWorkerScript.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6QmlXmlListModel.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6Quick.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6QuickControls2.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6QuickControls2Impl.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6QuickDialogs2.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6QuickDialogs2QuickImpl.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6QuickDialogs2Utils.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6QuickLayouts.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6QuickTemplates2.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6QuickTest.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6QuickWidgets.pc

PLIST_VARS+=	jit crosstools nativetools opengl

# Cross-built target tools use upstream's _native metadata suffix.
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
PLIST.crosstools= yes
.else
PLIST.nativetools= yes
.endif

# jit-enabled platforms per src/qml/configure.cmake.
# NetBSD-*-aarch64 could be added, but I/D cache flushing in ARM64Assembler.h is missing.
.if	\
	  !empty(MACHINE_PLATFORM:M*-*-i386) ||			\
	  !empty(MACHINE_PLATFORM:M*-*-x86_64) ||		\
	  !empty(MACHINE_PLATFORM:MLinux-*-*arm*) ||		\
	  !empty(MACHINE_PLATFORM:MLinux-*-aarch64*)
PLIST.jit=	yes
.endif

# installs .cpp.o file that should not be there
post-install:
	${RM} -f -r ${DESTDIR}${QTPREFIX}/lib/objects-Release
	${RM} -f -r ${DESTDIR}${QTPREFIX}/qml/Qt/test/controls/objects-Release

.if empty(PKG_OPTIONS:Mminimal-runtime)
.include "../../graphics/qt6-qtimageformats/buildlink3.mk"
.endif
.include "../../graphics/qt6-qtshadertools/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../lang/python/tool.mk"
.if empty(PKG_OPTIONS:Mminimal-runtime)
.include "../../lang/qt6-qtlanguageserver/buildlink3.mk"
.endif
BUILDLINK_DEPMETHOD.yoga=	build
.include "../../devel/yoga/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.if empty(PKG_BUILD_OPTIONS.qt6-qtbase:Msoftware-rendering)
.if empty(PKG_BUILD_OPTIONS.qt6-qtbase:Mvulkan-offscreen)
PLIST.opengl=	yes
.endif
.endif
.include "../../x11/qt6-qtbase/full-tools-required.mk"
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && \
    (${MACHINE_ARCH} == "aarch64" || ${MACHINE_ARCH} == "x86_64")
PKGREVISION=	9
.endif

.include "../../mk/bsd.pkg.mk"
