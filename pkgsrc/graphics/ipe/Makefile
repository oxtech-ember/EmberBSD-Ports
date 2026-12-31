# $NetBSD$

DISTNAME=	ipe-7.3.2
CATEGORIES=	graphics
MASTER_SITES=	${MASTER_SITE_GITHUB:=otfried/}
GITHUB_PROJECT=	ipe
GITHUB_TAG=	${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://ipe.otfried.org/
COMMENT=	Drawing editor for creating figures in PDF or (e)PS
LICENSE=	gnu-gpl-v3

BUILD_DIRS=	src
USE_LANGUAGES=	c c++
USE_CXX_FEATURES+=	c++23
USE_TOOLS+=	gmake pkg-config find sort sed

MAKE_ENV+=	IPEUI=QT
MAKE_ENV+=	IPEPREFIX=${PREFIX}
MAKE_ENV+=	INSTALL_ROOT=${DESTDIR}
MAKE_ENV+=	IPEMANDIR=${PREFIX}/${PKGMANDIR}/man1
MAKE_ENV+=	IPEAPPLICATIONS=${PREFIX}/share/applications
MAKE_ENV+=	IPEAPPLICATIONICONS=${PREFIX}/share/icons
MAKE_FLAGS+=	UNAME=${OPSYS}
MAKE_ENV+=	LUA_PACKAGE=lua-5.5
MAKE_ENV+=	IPECXX=${CXX:Q}
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtbase/pkgconfig.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
.include "../../x11/qt6-qtbase/host-tools.mk"
MAKE_ENV+=	MOC=${QT_HOST_PATH}/libexec/moc
.else
MAKE_ENV+=	MOC=${QTDIR}/libexec/moc
.endif

SUBST_CLASSES+=		ipescript
SUBST_STAGE.ipescript=	post-patch
SUBST_FILES.ipescript=	scripts/*.lua
SUBST_SED.ipescript=	-e '1s,/usr/bin/env ipescript.*,${PREFIX}/bin/ipescript,'

SUBST_CLASSES+=		ipeexec
SUBST_STAGE.ipeexec=	post-patch
SUBST_FILES.ipeexec=	doc/org.otfried.Ipe.desktop
SUBST_SED.ipeexec=	-e 's,^Exec=ipe ,Exec=${PREFIX}/bin/ipe ,'

NO_CONFIGURE=	yes
pre-build: qt6-pkgconfig

GENERATE_PLIST+=	cd ${DESTDIR:Q}${PREFIX:Q}; \
	${FIND} . \( -type f -o -type l \) -print | \
	${SED} 's,^[.]/,,' | ${SORT};

.include "../../graphics/cairo/buildlink3.mk"
.include "../../graphics/libspiro/buildlink3.mk"
.include "../../math/gsl/buildlink3.mk"
.include "../../devel/zlib/buildlink3.mk"
.include "../../graphics/freetype2/buildlink3.mk"
.include "../../graphics/png/buildlink3.mk"
.include "../../lang/lua55/buildlink3.mk"
.include "../../mk/jpeg.buildlink3.mk"
.include "../../sysutils/desktop-file-utils/desktopdb.mk"
.include "../../www/curl/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
