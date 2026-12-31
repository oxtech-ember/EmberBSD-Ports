# $NetBSD$
#
# EmberBSD port: PulseView for the Qt 6 desktop and shared sigrok stack.

DISTNAME=	pulseview-0.4.2
CATEGORIES=	misc
MASTER_SITES=	https://sigrok.org/download/source/pulseview/
EXTRACT_SUFX=	.tar.gz

MAINTAINER=	ports@emberbsd.invalid
HOMEPAGE=	https://sigrok.org/wiki/Sigrok-qt
COMMENT=	Qt 6 GUI for sigrok signal acquisition and protocol decoding
LICENSE=	gnu-gpl-v3

USE_LANGUAGES=	c c++
USE_TOOLS+=	pkg-config
USE_CXX_FEATURES+=	c++17
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POLICY_VERSION_MINIMUM=3.5
CMAKE_CONFIGURE_ARGS+=	-DENABLE_DECODE=ON
CMAKE_CONFIGURE_ARGS+=	-DENABLE_FLOW=OFF
CMAKE_CONFIGURE_ARGS+=	-DENABLE_TESTS=OFF

.include "../../devel/boost-libs/buildlink3.mk"
.include "../../devel/glib2/buildlink3.mk"
.include "../../devel/glibmm2.68/buildlink3.mk"
.include "../../devel/libsigrok/buildlink3.mk"
.include "../../devel/libsigrokdecode/buildlink3.mk"
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes"
.include "../../devel/qt6-qttools/host-tools.mk"
.else
TOOL_DEPENDS+=	qt6-qttools-[0-9]*:../../devel/qt6-qttools
.endif
.include "../../graphics/qt6-qtsvg/buildlink3.mk"
.include "../../x11/qt6-qtbase/buildlink3.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
