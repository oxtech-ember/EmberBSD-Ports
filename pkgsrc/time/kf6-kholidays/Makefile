# $NetBSD: Makefile,v 1.19 2026/09/06 10:05:19 markd Exp $

DISTNAME=	kholidays-${KF6VER}
CATEGORIES=	time

HOMEPAGE=	https://community.kde.org/Frameworks
COMMENT=	KDE library for regional holiday information
LICENSE=	gnu-lgpl-v2

.include "../../meta-pkgs/kde/kf6.mk"

USE_TOOLS+=	bison gm4 msgmerge
# Use the header of the selected scanner. Limit the target include path
# to the directory that contains the private copy of that header.
TOOL_DEPENDS+= flex>=2.6.4:../../devel/flex
CMAKE_CONFIGURE_ARGS+= -DFLEX_EXECUTABLE=${TOOLBASE:Q}/bin/flex
CMAKE_CONFIGURE_ARGS+= -DFLEX_INCLUDE_DIR=${WRKSRC:Q}/src/parsers/plan2

pre-configure:
	${RUN}${CP} ${TOOLBASE:Q}/include/FlexLexer.h \
	    ${WRKSRC}/src/parsers/plan2/FlexLexer.h

.include "../../devel/qt6-qttools/buildlink3.mk"
.include "../../lang/qt6-qtdeclarative/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
