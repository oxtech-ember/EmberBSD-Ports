# $NetBSD: Makefile,v 1.3 2026/08/07 10:30:48 kikadf Exp $

.include "../../graphics/vulkan-headers/Makefile.common"

GITHUB_TAG=	v${VULKAN_LOADER_VERSION}

DISTNAME=	vulkan-loader-${VULKAN_LOADER_VERSION}
CATEGORIES=	graphics
GITHUB_PROJECT=	Vulkan-Loader
EXTRACT_USING=	bsdtar

MAINTAINER=	nros@NetBSD.org
HOMEPAGE=	https://github.com/KhronosGroup/Vulkan-Loader/
COMMENT=	Loader for Vulkan Graphics API
LICENSE=	apache-2.0

WRKSRC=		${WRKDIR}/${GITHUB_PROJECT}-${VULKAN_LOADER_VERSION}
USE_TOOLS+=	pkg-config

USE_CC_FEATURES=	c99
# Warning: reference to the libc supplied alloca(3); this most likely will not work. Please use the compiler provided version of alloca(3), by supplying the appropriate compiler flags (e.g. -std=gnu99).
FORCE_C_STD=		gnu99

PLIST_SUBST+=	LIBVERSION=${VULKAN_LOADER_VERSION}

CMAKE_CONFIGURE_ARGS+=	-DBUILD_TESTS=OFF
CMAKE_CONFIGURE_ARGS+=	-DFALLBACK_CONFIG_DIRS="${PKG_SYSCONFDIR}/xdg"
CMAKE_CONFIGURE_ARGS+=	-DFALLBACK_DATA_DIRS="${X11BASE}/share:${PREFIX}/share:/usr/share"

CFLAGS.NetBSD+=	-D_NETBSD_SOURCE

PKGCONFIG_OVERRIDE+=	loader/vulkan.pc.in

.include "../../devel/cmake/build.mk"
.include "../../lang/python/tool.mk"
.include "../../mk/bsd.prefs.mk"
PLIST_VARS+=	darwin elf
.if ${OPSYS} == "Darwin"
PLIST.darwin=	yes
CMAKE_CONFIGURE_ARGS+=	-DLOADER_BUILD_FRAMEWORK=OFF
.else
PLIST.elf=	yes
.endif
.if ${OPSYS} != "Darwin"
.include "../../sysutils/libpciaccess/buildlink3.mk"
.endif
BUILDLINK_API_DEPENDS.vulkan-headers+=	vulkan-headers>=${VULKAN_LOADER_VERSION}
.include "../../graphics/vulkan-headers/buildlink3.mk"
.include "../../x11/libX11/buildlink3.mk"
.include "../../x11/libxcb/buildlink3.mk"
.include "../../x11/libXext/buildlink3.mk"
.include "../../mk/dlopen.buildlink3.mk"
.include "../../mk/pthread.buildlink3.mk"

# Reissue the netbsd-11 amd64 package without the 11.99.11 label.
.include "../../mk/bsd.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "x86_64"
PKGREVISION=	1 # base: EmberBSD 11.2
.endif

.include "../../mk/bsd.pkg.mk"
