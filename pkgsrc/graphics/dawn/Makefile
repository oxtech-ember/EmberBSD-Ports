# SPDX-License-Identifier: BSD-2-Clause
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME=	dawn-20261225.195847
CATEGORIES=	graphics
MASTER_SITES=	${MASTER_SITE_GITHUB:=google/}
GITHUB_TAG=	v${PKGVERSION_NOREV}

HOMEPAGE=	https://github.com/google/dawn/
COMMENT=	Native WebGPU libraries for the Vulkan backend
LICENSE=	modified-bsd AND apache-2.0 AND mit

PATCH_STRIP=		-p1
USE_LANGUAGES=		c c++
USE_CXX_FEATURES=	c++20
USE_TOOLS+=		find sort
PYTHON_FOR_BUILD_ONLY=	tool
TOOL_DEPENDS+=		${PYPKGPREFIX}-jinja2-[0-9]*:../../textproc/py-jinja2
TOOL_DEPENDS+=		${PYPKGPREFIX}-markupsafe-[0-9]*:../../textproc/py-markupsafe
DEPENDS+=		vulkan-loader>=1.4.357.0:../../graphics/vulkan-loader
BUILD_TARGET=		dawn_package
CMAKE_REQD+=		3.28
CMAKE_CONFIGURE_ARGS+=	-C ${FILESDIR}/options.cmake
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_PROJECT_Dawn_INCLUDE=${FILESDIR}/provider.cmake
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_INSTALL_RPATH=${PREFIX}/lib
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_BUILD_TYPE=Release
CMAKE_CONFIGURE_ARGS+=	-DCMAKE_POSITION_INDEPENDENT_CODE=ON
CMAKE_CONFIGURE_ARGS+=	-DEMBER_DAWN_VERSION=${PKGVERSION_NOREV}
CMAKE_CONFIGURE_ARGS+=	-DDAWN_JINJA2_DIR:STRING= -DDAWN_MARKUPSAFE_DIR:STRING=
CMAKE_CONFIGURE_ARGS+=	-DPython3_EXECUTABLE=${TOOL_PYTHONBIN}
CMAKE_CONFIGURE_ARGS+=	-DPython_EXECUTABLE=${TOOL_PYTHONBIN}
CMAKE_CONFIGURE_ARGS+=	-DFETCHCONTENT_FULLY_DISCONNECTED=ON
.include "../../mk/bsd.prefs.mk"
.if ${OPSYS} == "NetBSD"
CXXFLAGS+=	-D_NETBSD_SOURCE -include locale.h
.endif

post-extract:
	${CP} ${FILESDIR}/DawnConfig.cmake ${WRKSRC}/
	${CAT} ${FILESDIR}/install.cmake >> ${WRKSRC}/CMakeLists.txt

do-install:
	${SETENV} DESTDIR=${DESTDIR:Q} ${CMAKE} --install ${WRKSRC}/${CMAKE_BUILD_DIR} --component EmberDawn

GENERATE_PLIST+=	cd ${DESTDIR}${PREFIX}; ${FIND} include lib share \( -type f -o -type l \) -print | ${SORT};

.include "../../devel/abseil/buildlink3.mk"
.include "../../graphics/vulkan-utility-libraries/buildlink3.mk"
.include "../../graphics/vulkan-loader/buildlink3.mk"
.include "../../parallel/spirv-headers/buildlink3.mk"
BUILDLINK_DEPMETHOD.spirv-tools=	build
.include "../../parallel/spirv-tools/buildlink3.mk"
.include "../../lang/python/tool.mk"
.include "../../devel/cmake/build.mk"
.include "../../mk/bsd.pkg.mk"
