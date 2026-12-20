# $NetBSD: Makefile,v 1.38 2026/09/02 19:01:43 wiz Exp $

DISTNAME=	qttools-everywhere-src-${QTVERSION}
PKGNAME=	qt6-qttools-${QTVERSION}
.include "package-revisions.mk"
PKGREVISION=	${QTTOOLS_NATIVE_REVISION}
COMMENT=	Qt6 development tools
CATEGORIES=	devel
LICENSE=	gnu-lgpl-v3 OR gnu-gpl-v2 OR gnu-gpl-v3

.include "../../x11/qt6-qtbase/Makefile.common"

PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6Designer.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6Help.pc
PKGCONFIG_OVERRIDE+=	lib/pkgconfig/Qt6UiTools.pc

# Runtime package without libclang: QDoc is the only libclang consumer.
# Lupdate keeps its built-in C++ parser. Desktop closures stay free of the
# Clang and LLVM SDK packages.
CMAKE_CONFIGURE_ARGS+= -DFEATURE_clang=OFF -DFEATURE_qdoc=OFF
CMAKE_CONFIGURE_ARGS+= -DCMAKE_DISABLE_FIND_PACKAGE_WrapLibClang=ON

.include "options.mk"
.if !empty(PKG_OPTIONS:Mhost-tools)
# The host-tools package does not build Assistant and has no litehtml edge.
PKGREVISION=	${QTTOOLS_HOST_TOOLS_REVISION}
.elif ${USE_CROSS_COMPILE:Uno:tl} != "yes"
# Only the regular native package builds Assistant against shared litehtml.
.  if ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
PKGREVISION= ${QTTOOLS_NETBSD_AMD64_FULL_REVISION}
.  elif ${OPSYS} == "NetBSD"
PKGREVISION= ${QTTOOLS_NETBSD_FULL_REVISION}
.  endif
CMAKE_CONFIGURE_ARGS+= -DQLITEHTML_USE_SYSTEM_LITEHTML=ON
.endif
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
# Cross builds import the native Linguist and Tools tool packages.
.include "host-tools.mk"
.endif

# The host Qt has tools only, so it has no qhelpgenerator. A cross build
# must import that host tool for Assistant and the full QtHelp library.
# Cross builds do not package Assistant or QtHelp. FEATURE_fullqthelp=ON
# also stops the reduced QtHelp library.
PLIST_VARS+=	help
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
CMAKE_CONFIGURE_ARGS+=	-DFEATURE_assistant=OFF -DFEATURE_fullqthelp=ON
.else
PLIST.help=	yes
.endif

.if ${USE_CROSS_COMPILE:Uno:tl} != "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64" && empty(PKG_OPTIONS:Mhost-tools)
# Keep native qmake metadata independent of the temporary buildlink tree.
post-install: qttools-native-prl
.PHONY: qttools-native-prl
qttools-native-prl:
	${TOOL_PYTHONBIN:Q} -B ${FILESDIR:Q}/native-prl.py \
	    ${DESTDIR:Q}${QTPREFIX:Q} ${WRKDIR:Q} ${PREFIX:Q}
.endif

# Designer resource compression uses libzstd directly.
.include "../../archivers/zstd/buildlink3.mk"
.if empty(PKG_OPTIONS:Mhost-tools)
.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.  if ${USE_CROSS_COMPILE:Uno:tl} != "yes"
.include "../../www/litehtml/buildlink3.mk"
.  endif
.endif
.include "../../x11/qt6-qtbase/buildlink3.mk"

# QtTools builds UiPlugin and UiTools when QtBase provides Qt Widgets.
.if !empty(PKG_OPTIONS:Mhost-tools)
PLIST_VARS+=	hostwidgets
.  if empty(PKG_BUILD_OPTIONS.qt6-qtbase:Mhost-tools)
PLIST.hostwidgets=	yes
.  endif
.endif
.include "../../mk/bsd.pkg.mk"
