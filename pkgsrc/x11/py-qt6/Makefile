# $NetBSD: Makefile,v 1.38 2026/09/02 19:05:24 wiz Exp $

DISTNAME=	pyqt6-6.12.2
PKGNAME=	${PYPKGPREFIX}-${DISTNAME:S/py//}
CATEGORIES=	x11 python
MASTER_SITES=	${MASTER_SITE_PYPI:=P/PyQt6/}

MAINTAINER=	pkgsrc-users@NetBSD.org
COMMENT=	Python binding for Qt6
HOMEPAGE=	https://www.riverbankcomputing.com/software/pyqt/
LICENSE=	gnu-gpl-v3

TOOL_DEPENDS+=	${PYPKGPREFIX}-qt-builder>=1.21.0:../../x11/py-qt-builder
TOOL_DEPENDS+=	${PYPKGPREFIX}-sip6>=6.17.3:../../x11/py-sip6
# Binaries won't work without this:
DEPENDS+=	${PYPKGPREFIX}-sip-qt6>=13.13.2:../../x11/py-sip-qt6

USE_LANGUAGES=	c c++
USE_TOOLS+=	gmake pkg-config

SUBST_CLASSES+=		x11lib
SUBST_STAGE.x11lib=	pre-configure
SUBST_MESSAGE.x11lib=	Fixing rpath for X11 and pulseaudio libraries.
SUBST_FILES.x11lib+=	designer/designer.pro-in
SUBST_FILES.x11lib+=	qmlscene/qmlscene.pro-in
SUBST_SED.x11lib+=	-e 's,@X11LIB@,${X11BASE}/lib,'

SUBST_CLASSES+=		keypad
SUBST_STAGE.keypad=	pre-configure
SUBST_MESSAGE.keypad=	Removing the edit focus events that Qt 6.12 dropped.
SUBST_FILES.keypad=	sip/QtCore/qcoreevent.sip
SUBST_SED.keypad=	-e '/^[ \t]*EnterEditFocus,$$/d' -e '/^[ \t]*LeaveEditFocus,$$/d'

# QtTest macros such as QTEST_ASSERT store __FILE__ of the Qt headers.  The module
# is built in a temporary directory three levels below the root, so the path of the
# headers is relative to it.  Map that path to the installed one.
CWRAPPERS_APPEND.cxx+=	-fmacro-prefix-map=../../..${WRKDIR}/.buildlink=${PREFIX}

pre-configure:
	${LN} -sf ${QT6_QMAKE} ${BUILDLINK_DIR}/bin/qmake

.include "../../mk/bsd.prefs.mk"

.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
# Capture config-tests/cfgtest_*.cpp on the target with the packaged Qt.
# Each program writes one result per line to the file in argv[1].
MAKE_ENV+=	EMBER_QT_TESTS=${FILESDIR}/qt6-${OPSYS:tl}-${MACHINE_ARCH}.json
MAKE_ENV+=	EMBER_QT_PYINC=${BUILDLINK_DIR}/${PYINC}
MAKE_ENV+=	EMBER_QT_PYLIB=${BUILDLINK_DIR}/lib
.endif

# Let SIP's make subprocess join the bulk FIFO. Passing --jobs here would
# create a private serial make and would bypass the cross-bulk worker.
.if defined(EMBERBSD_BULK_WORKER_RUNNER) && defined(EMBERBSD_BULK_WORKER_BUDGET)
MAKE_ENV+=	PATH=${WRKDIR}/pyqt6-make:${PATH:Q}
MAKE_ENV+=	PYQT6_GMAKE=${GMAKE:Q}
MAKE_ENV+=	PYQT6_WORKER_PYTHON=${EMBERBSD_HOST_PYTHON:Q}
MAKE_ENV+=	PYQT6_WORKER_RUNNER=${EMBERBSD_BULK_WORKER_RUNNER:Q}
MAKE_ENV+=	PYQT6_WORKER_BUDGET=${EMBERBSD_BULK_WORKER_BUDGET:Q}
MAKE_ENV+=	PYQT6_WORKER_JOBS=${_MAKE_JOBS_N:U1}
MAKE_ENV+=	PYQT6_WORKER_SAFE=${MAKE_JOBS_SAFE:Uyes:tl}
MAKE_ENV+=	PYQT6_WORKER_CAPPED=${MAKE_JOBS.${PKGPATH}:Dyes:Uno}
MAKE_ENV+=	PYQT6_SDK_SOURCE=${EMBERBSD_SDK_SOURCE:Q}
pre-build: pyqt6-make-wrapper
.PHONY: pyqt6-make-wrapper
pyqt6-make-wrapper:
	${MKDIR} ${WRKDIR}/pyqt6-make
	${LN} -sf ${FILESDIR}/pyqt6-make ${WRKDIR}/pyqt6-make/make
.elif defined(MAKE_JOBS) && !empty(MAKE_JOBS) && !(defined(MAKE_JOBS_SAFE) && ${MAKE_JOBS_SAFE:U:tl} == no)
WHEEL_ARGS+=	-C=--jobs=${MAKE_JOBS}
.endif
# for debugging
#WHEEL_ARGS+=	-C=--verbose

.if ${OPSYS} == "Darwin"
.PHONY: fix-darwin-install-name
post-install: fix-darwin-install-name
fix-darwin-install-name:
	${FIND} ${DESTDIR}${PREFIX} -name '*.so' -or -name '*.dylib' |	\
		while read lib; do					\
		libname=`basename $${lib}`;				\
		libdir=`dirname $${lib} | sed -e 's,${DESTDIR},,'`;	\
		install_name_tool -id $${libdir}/$${libname} $${lib};	\
	done
.endif

post-install:
.for bin in pylupdate6 pyuic6
	cd ${DESTDIR}${PREFIX}/bin && \
	${MV} ${bin} ${bin}-${PYVERSSUFFIX} || ${TRUE}
.endfor

.include "../../audio/qt6-qtspeech/buildlink3.mk"
.include "../../comms/qt6-qtconnectivity/buildlink3.mk"
.include "../../devel/qt6-qttools/buildlink3.mk"
.include "../../graphics/qt6-qtcharts/buildlink3.mk"
.include "../../graphics/qt6-qtquick3d/buildlink3.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../geography/qt6-qtlocation/buildlink3.mk"
.include "../../geography/qt6-qtpositioning/buildlink3.mk"
.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.include "../../misc/qt6-qtsensors/buildlink3.mk"
.include "../../multimedia/qt6-qtmultimedia/buildlink3.mk"
.include "../../net/qt6-qtwebsockets/buildlink3.mk"
.include "../../net/qt6-qtremoteobjects/buildlink3.mk"
.include "../../sysutils/py-dbus/buildlink3.mk"
.include "../../www/qt6-qtwebchannel/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtbase/qmake.mk"
.include "../../x11/qt6-qtserialport/buildlink3.mk"
.include "../../lang/python/wheel.mk"
.include "../../mk/bsd.pkg.mk"
