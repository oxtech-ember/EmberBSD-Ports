# $NetBSD$

DISTNAME=	qwt-6.3.0
PKGNAME=	${DISTNAME:S/qwt/qwt6-qt6/}
CATEGORIES=	x11
MASTER_SITES=	${MASTER_SITE_SOURCEFORGE:=qwt/}
EXTRACT_SUFX=	.tar.bz2

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://qwt.sourceforge.io/
COMMENT=	Qt widget library for technical purposes (Qt6)
LICENSE=	gnu-lgpl-v2

EXTRACT_USING=	bsdtar
USE_LANGUAGES=	c++
USE_LIBTOOL=	yes
USE_TOOLS+=	gmake
AUTO_MKDIRS=	yes

INSTALL_MAKE_FLAGS+=	INSTALL_ROOT=${DESTDIR}
CONFIGURE_ENV+=	PREFIX=${PREFIX}

post-extract:
	${RM} -f ${WRKSRC}/doc/html/_form*
	${RM} -f ${WRKSRC}/doc/html/functions_*~.html

do-configure:
	cd ${WRKSRC} && ${SETENV} ${CONFIGURE_ENV} ${QT6_QMAKE} -o Makefile qwt.pro

CHECK_SHLIBS_SKIP+=	qt6/plugins/designer/libqwt_designer_plugin.so
CHECK_SHLIBS_SKIP+=	qt6/plugins/designer/libqwt_designer_plugin.dylib

.include "../../mk/bsd.prefs.mk"

.if ${OPSYS} == "Darwin"
CWRAPPERS_APPEND.cxx+=	-Wl,-headerpad_max_install_names
.endif

post-install:
.if ${OPSYS} == "Darwin"
	install_name_tool \
	  -id       ${PREFIX}/qwt-6.3.0-qt6/lib/libqwt.${PKGVERSION_NOREV}.dylib \
	  ${DESTDIR}${PREFIX}/qwt-6.3.0-qt6/lib/libqwt.${PKGVERSION_NOREV}.dylib
	install_name_tool \
	  -id       ${PREFIX}/qt6/plugins/designer/libqwt_designer_plugin.dylib \
	  ${DESTDIR}${PREFIX}/qt6/plugins/designer/libqwt_designer_plugin.dylib
	install_name_tool -change libqwt.6.dylib \
	  ${PREFIX}/qwt-6.3.0-qt6/lib/libqwt.${PKGVERSION_NOREV}.dylib \
	  ${DESTDIR}${PREFIX}/qt6/plugins/designer/libqwt_designer_plugin.dylib
.endif

.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../x11/qt6-qtbase/qmake.mk"
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../devel/qt6-qttools/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
