# $NetBSD$
# Origin: EmberBSD contributors (AI-assisted).
DISTNAME= embree-4.5.0
CATEGORIES= graphics
MASTER_SITES= ${MASTER_SITE_GITHUB:=RenderKit/}
GITHUB_PROJECT= embree
GITHUB_TAG= v${PKGVERSION_NOREV}
MAINTAINER= pkgsrc-users@NetBSD.org
HOMEPAGE= https://www.embree.org/
COMMENT= CPU ray tracing kernels
LICENSE= apache-2.0

USE_LANGUAGES= c c++
USE_CXX_FEATURES= c++17
CMAKE_CONFIGURE_ARGS+= -DEMBREE_TUTORIALS=OFF
CMAKE_CONFIGURE_ARGS+= -DEMBREE_FILTER_FUNCTION=ON
CMAKE_CONFIGURE_ARGS+= -DFETCHCONTENT_FULLY_DISCONNECTED=ON

PLIST_VARS+= darwin elf

# The global-variable check only warns.  Keep it working without objdump.
SUBST_CLASSES+=			check-globals
SUBST_STAGE.check-globals=	pre-configure
SUBST_FILES.check-globals=	common/cmake/check_globals.cmake
SUBST_SED.check-globals=	-e 's,";" output $${output}),";" output "$${output}"),'
SUBST_MESSAGE.check-globals=	Quoting the objdump output.

.include "../../mk/bsd.prefs.mk"
.if ${OPSYS} == "Darwin"
PLIST.darwin= yes
.else
PLIST.elf= yes
.endif
.include "../../mk/emberbsd-native-cxx-runtime.mk"

.include "../../devel/cmake/build.mk"
.include "../../parallel/threadingbuildingblocks/buildlink3.mk"
.include "../../mk/pthread.buildlink3.mk"
.include "../../mk/bsd.pkg.mk"
