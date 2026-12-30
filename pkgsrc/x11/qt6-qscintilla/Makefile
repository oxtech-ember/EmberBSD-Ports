# $NetBSD: Makefile,v 1.13 2026/09/02 19:05:31 wiz Exp $

PKGREVISION= 13
.include "../../x11/qt6-qscintilla/Makefile.common"

PKGNAME=	qt6-${DISTNAME:S/_src//:tl}
COMMENT=	Scintilla C++ editor class for Qt6

BUILD_DIRS=	src

USE_TOOLS+=	gmake

MAKE_ENV+=	QTPREFIX=${QTDIR}
INSTALL_ENV+=	INSTALL_ROOT=${DESTDIR}

.include "../../x11/qt6-qtbase/qmake.mk"

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
QT6_QSCI_ARGS=	'QMAKE_LINK_SHLIB_CMD=$$$$QMAKE_CXX $$$$QMAKE_LFLAGS_SHLIB $$(LFLAGS) $$$$QMAKE_LFLAGS -o $$(TARGETD) $$(OBJECTS) $$(OBJMOC) $$(LIBS)'
.endif

do-configure:
	cd ${WRKSRC}/src && ${QT6_QMAKE} -o Makefile qscintilla.pro ${QT6_QSCI_ARGS}

.include "../../mk/bsd.prefs.mk"
.if ${OPSYS} != "Darwin"
.include "../../graphics/MesaLib/buildlink3.mk"
.endif
.if ${OPSYS} == "Darwin" && ${USE_CROSS_COMPILE:Uno:tl} != "yes"
post-install:
	install_name_tool -id ${QTDIR}/lib/libqscintilla2_qt6.15.2.1.dylib \
	${DESTDIR}${QTDIR}/lib/libqscintilla2_qt6.15.2.1.dylib
.endif

.include "../../mk/bsd.pkg.mk"
