# $NetBSD: Makefile,v 1.13 2026/09/02 19:05:31 wiz Exp $

PKGREVISION= 13
.include "../../x11/qt6-qscintilla/Makefile.common"

PKGNAME=	qt6-${DISTNAME:S/_src//:tl}
COMMENT=	Scintilla C++ editor class for Qt6

BUILD_DIRS=	src

USE_TOOLS+=	gmake

MAKE_ENV+=	QTPREFIX=${QTDIR}
INSTALL_ENV+=	INSTALL_ROOT=${DESTDIR}

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
# Run Qt's host qmake with target Qt metadata and the native host generators.
QT6_TARGET_PREFIX=	${PREFIX}/qt6
QT6_TARGET_SYSROOT=	${EMBERBSD_CROSS_SYSROOT}
QT6_TARGET_DATA=	${QT6_TARGET_SYSROOT}${QT6_TARGET_PREFIX}

pre-configure: qt6-qscintilla-write-qtconf
.PHONY: qt6-qscintilla-write-qtconf
qt6-qscintilla-write-qtconf:
	${MKDIR} ${WRKDIR}
	${PRINTF} '%s\n' \
		'[Paths]' \
		'Prefix=${QT6_TARGET_PREFIX}' \
		'Headers=${QT6_TARGET_PREFIX}/include' \
		'Libraries=${QT6_TARGET_PREFIX}/lib' \
		'LibraryExecutables=${QT6_TARGET_PREFIX}/libexec' \
		'Binaries=${QT6_TARGET_PREFIX}/bin' \
		'Plugins=${QT6_TARGET_PREFIX}/plugins' \
		'QmlImports=${QT6_TARGET_PREFIX}/qml' \
		'Data=${QT6_TARGET_PREFIX}' \
		'ArchData=${QT6_TARGET_PREFIX}' \
		'HostPrefix=${QT_HOST_PATH}' \
		'HostData=${QT6_TARGET_DATA}' \
		'HostBinaries=${QT_HOST_PATH}/bin' \
		'HostLibraries=${QT_HOST_PATH}/lib' \
		'HostLibraryExecutables=${QT_HOST_PATH}/libexec' \
		'Sysroot=${QT6_TARGET_SYSROOT}' \
		'SysrootifyPrefix=false' \
		'TargetSpec=netbsd-g++' \
		'HostSpec=netbsd-g++' \
		> ${WRKDIR}/qt6-qscintilla.conf

do-configure:
	cd ${WRKSRC}/src && ${QT_HOST_PATH}/bin/qmake6 \
		-qtconf ${WRKDIR}/qt6-qscintilla.conf \
		-spec ${QT6_TARGET_DATA}/mkspecs/netbsd-g++ \
		-o Makefile qscintilla.pro \
		-early QMAKE_CC=${CC:Q} QMAKE_CXX=${CXX:Q} \
		QMAKE_LINK=${CXX:Q} QMAKE_LINK_SHLIB=${CXX:Q} \
		QMAKE_LINK_C=${CC:Q} QMAKE_LINK_C_SHLIB=${CC:Q} \
		-after QMAKE_MOC=${QT_HOST_PATH}/libexec/moc \
		QMAKE_RCC=${QT_HOST_PATH}/libexec/rcc \
		QMAKE_UIC=${QT_HOST_PATH}/libexec/uic \
		'QMAKE_LINK_SHLIB_CMD=$$$$QMAKE_CXX $$$$QMAKE_LFLAGS_SHLIB $$(LFLAGS) $$$$QMAKE_LFLAGS -o $$(TARGETD) $$(OBJECTS) $$(OBJMOC) $$(LIBS)'
.else
do-configure:
	cd ${WRKSRC}/src && ${QTDIR}/bin/qmake -o Makefile qscintilla.pro
.endif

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
