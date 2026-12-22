# $NetBSD$

# to get current vulkan SDK version, but we need to override GITHUB_TAG locally
.include "../../graphics/vulkan-headers/Makefile.common"

DISTNAME=	shaderc-2026.5
CATEGORIES=	graphics
MASTER_SITES=	${MASTER_SITE_GITHUB:=google/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

MAINTAINER=	pkgsrc-users@NetBSD.org
HOMEPAGE=	https://github.com/google/shaderc
COMMENT=	Tools, libraries, and tests for Vulkan shader compilation
LICENSE=	apache-2.0

USE_TOOLS+=	pkg-config

CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DSHADERC_SKIP_EXAMPLES=ON
CMAKE_CONFIGURE_ARGS+=	-DSHADERC_SKIP_TESTS=ON
CMAKE_CONFIGURE_ARGS+=	-DSHADERC_SKIP_COPYRIGHT_CHECK=ON

PKGCONFIG_OVERRIDE+=	cmake/shaderc.pc.in
PKGCONFIG_OVERRIDE+=	cmake/shaderc_combined.pc.in
PKGCONFIG_OVERRIDE+=	cmake/shaderc_static.pc.in

# Remove third_party dir to avoid symbol conflicts with installed spirv-tools.
pre-configure:
	${RM} -f -r ${WRKSRC}/third_party

pre-build:
	${ECHO} "\"${PKGNAME}\"" > ${WRKSRC}/${CMAKE_BUILD_DIR}/build-version.inc

.include "../../mk/bsd.prefs.mk"
.if !empty(EMBERBSD_SDK_SOURCE)
.include "../../mk/configure/ember-cmake-generator.mk"
.endif
.include "../../devel/cmake/build.mk"
BUILDLINK_API_DEPENDS.glslang+=		glslang>=16.7.0
.include "../../graphics/glslang/buildlink3.mk"
BUILDLINK_API_DEPENDS.spirv-headers+=	spirv-headers>=1.202610.0pre20261120
.include "../../lang/python/tool.mk"
.include "../../parallel/spirv-headers/buildlink3.mk"
BUILDLINK_API_DEPENDS.spirv-tools+=	spirv-tools>=2026.5
.include "../../parallel/spirv-tools/buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
