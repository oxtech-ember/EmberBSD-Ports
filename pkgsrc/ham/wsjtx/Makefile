# WSJT-X upstream 3.0.2, the current general availability release.

DISTNAME=	wsjtx-3.0.2
DISTFILES=	${DISTNAME}-src.tar.gz
CATEGORIES=	ham
MASTER_SITES=	https://github.com/WSJTX/wsjtx/releases/download/v${PKGVERSION_NOREV}/
EXTRACT_SUFX=	.tar.gz

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://wsjtx.github.io/wsjtx/
COMMENT=	Weak signal communication by Joe Taylor (K1JT)
LICENSE=	gnu-gpl-v3

WRKSRC=		${WRKDIR}/${DISTNAME}

USE_LANGUAGES=	c c++ fortran
USE_TOOLS+=	pkg-config

SUBST_CLASSES+=		qtpaths
SUBST_STAGE.qtpaths=	pre-configure
SUBST_FILES.qtpaths=	Configuration.cpp Transceiver/TCITransceiver.cpp
SUBST_FILES.qtpaths+=	logbook/AD1CCty.cpp logbook/WorkedBefore.cpp
SUBST_FILES.qtpaths+=	widgets/logqso.cpp widgets/mainwindow.cpp
SUBST_SED.qtpaths=	-e 's/QStandardPaths::DataLocation/QStandardPaths::AppLocalDataLocation/g'

.include "../../devel/cmake/build.mk"

CMAKE_CONFIGURE_ARGS+=	-DWSJT_SKIP_MANPAGES=ON
CMAKE_CONFIGURE_ARGS+=	-DWSJT_GENERATE_DOCS=OFF
CMAKE_CONFIGURE_ARGS+=	-DWSJT_BUILD_TESTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DWSJT_SKIP_MAP65=ON
CMAKE_CONFIGURE_ARGS+=	-DWSJT_SKIP_BUNDLE_FIXUP=ON
CMAKE_CONFIGURE_ARGS+=	-DWSJT_QMAKE_EXECUTABLE:FILEPATH=${QT6_QMAKE}
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_DOCDIR=share/doc/wsjtx

post-patch:
	${RUN} if [ ${FC:T:Q} = flang ]; then \
	    cd ${WRKSRC:Q} && ${CMAKE} -P ${FILESDIR:Q}/fortran-locations.cmake; \
	fi

# Preserve the command names used in the WSJT-X documentation.
post-install:
.for tool in rigctl rigctld rigctlcom
	${LN} -s ${tool} ${DESTDIR}${PREFIX}/bin/${tool}-wsjtx
.endfor

.include "../../devel/boost-libs/buildlink3.mk"
BUILDLINK_API_DEPENDS.hamlib+=	hamlib>=4.7.2
.include "../../ham/hamlib/buildlink3.mk"
.include "../../math/fftw/buildlink3.mk"
.if empty(PKG_BUILD_OPTIONS.fftw:Mfftw-fortran)
PKG_FAIL_REASON+=	"math/fftw must be built with fftw-fortran enabled."
.endif
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtbase/qmake.mk"
.include "../../x11/qt6-qtserialport/buildlink3.mk"
.include "../../multimedia/qt6-qtmultimedia/buildlink3.mk"
.include "../../devel/qt6-qttools/buildlink3.mk"
.include "../../x11/qcustomplot/buildlink3.mk"
.include "../../net/qt6-qtwebsockets/buildlink3.mk"
.include "../../mk/pthread.buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
