# $NetBSD: Makefile,v 1.56 2026/09/02 19:00:57 wiz Exp $

DISTNAME=	openal-soft-1.25.2
PKGREVISION=	3
CATEGORIES=	audio
MASTER_SITES=	https://openal-soft.org/openal-releases/
EXTRACT_SUFX=	.tar.bz2

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://openal-soft.org/
COMMENT=	Software implementation of the OpenAL 3D audio API
LICENSE=	gnu-lgpl-v2

USE_CXX_FEATURES=	c++20
USE_LANGUAGES=		c c++
USE_TOOLS+=		gmake pkg-config

PKGCONFIG_OVERRIDE+=	openal.pc.in
PKG_SYSCONFSUBDIR=	openal

CMAKE_CONFIGURE_ARGS+=	-DALSOFT_EXAMPLES=OFF
CMAKE_CONFIGURE_ARGS+=	-DALSOFT_UTILS=ON
CMAKE_CONFIGURE_ARGS+=	-DALSOFT_NO_CONFIG_UTIL=ON
CMAKE_CONFIGURE_ARGS+=	-DALSOFT_RTKIT=OFF
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POLICY_VERSION_MINIMUM=3.5

SUBST_CLASSES+=		alconf
SUBST_STAGE.alconf=	pre-configure
SUBST_FILES.alconf=	alc/alconfig.cpp
SUBST_SED.alconf=	-e 's,"/etc/openal/alsoft[.]conf","${PKG_SYSCONFDIR}/alsoft.conf",'

CFLAGS.NetBSD+=	-D_NETBSD_SOURCE
CFLAGS.SunOS+=	-D__EXTENSIONS__

BUILDLINK_TRANSFORM+=		rm:-Wall
BUILDLINK_TRANSFORM.SunOS+=	rm:-Wl,--version-script=${WRKSRC}/libopenal.version

CONF_FILES+=	${PREFIX}/share/openal/alsoftrc.sample ${PKG_SYSCONFDIR}/alsoft.conf

.include "../../mk/bsd.prefs.mk"

.if ${OPSYS} == "SunOS" || ${OPSYS} == "NetBSD"
CMAKE_CONFIGURE_ARGS+=	-DALSOFT_BACKEND_SOLARIS=ON
CMAKE_CONFIGURE_ARGS+=	-DALSOFT_REQUIRE_SOLARIS=ON
.endif

.include "../../mk/oss.buildlink3.mk"

.if ${OSS_TYPE} != "none"
CMAKE_CONFIGURE_ARGS+=	-DALSOFT_BACKEND_OSS=ON
CMAKE_CONFIGURE_ARGS+=	-DALSOFT_REQUIRE_OSS=ON
SUBST_CLASSES+=		oss
SUBST_STAGE.oss=	pre-configure
SUBST_MESSAGE.oss=	Fixing default OSS device references.
SUBST_FILES.oss=	alc/backends/oss.cpp
SUBST_SED.oss=		-e 's,/dev/dsp,${DEVOSSAUDIO},'
.endif

INSTALLATION_DIRS+= share/licenses/openal-soft
post-install:
	${INSTALL_DATA} ${WRKSRC}/COPYING ${DESTDIR}${PREFIX}/share/licenses/openal-soft/COPYING

.include "options.mk"

.include "../../devel/cmake/build.mk"
.include "../../audio/libmysofa/buildlink3.mk"
.include "../../mk/atomic64.mk"
.include "../../mk/dlopen.buildlink3.mk"
.include "../../mk/pthread.buildlink3.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
PKGREVISION=	4	# Record the base libc SONAME.
.endif

.include "../../mk/bsd.pkg.mk"
