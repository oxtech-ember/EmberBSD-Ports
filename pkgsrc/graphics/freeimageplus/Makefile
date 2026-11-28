# Origin: EmberBSD, current C++ wrapper using the common FreeImage C library.
.include "../../graphics/freeimage/Makefile.common"

PKGNAME=	freeimageplus-3.19.33
MAINTAINER=	pkgsrc-users@NetBSD.org
COMMENT=	C++ wrapper for the maintained FreeImage library
CMAKE_CONFIGURE_ARGS+=	-DFREEIMAGE_SOURCE_ROOT=${WRKSRC}
TEST_TARGET=		test

pre-configure:
	${CP} ${FILESDIR}/CMakeLists.txt ${WRKSRC}/CMakeLists.txt

BUILDLINK_API_DEPENDS.freeimage+=	freeimage>=3.19.33
.include "../../graphics/freeimage/buildlink3.mk"
.include "../../mk/bsd.prefs.mk"
PLIST_VARS+=		darwin elf
.if ${OPSYS} == "Darwin"
PLIST.darwin=		yes
.else
PLIST.elf=		yes
.endif

.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.fast.prefs.mk"
.if ${USE_CROSS_COMPILE:Uno:tl} == "yes" && ${OPSYS} == "NetBSD" && ${MACHINE_ARCH} == "aarch64"
PKGREVISION=	1	# Reissue the occupied AArch64 name.
.endif

.include "../../mk/bsd.pkg.mk"
