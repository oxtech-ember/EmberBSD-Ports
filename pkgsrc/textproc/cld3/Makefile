# $NetBSD$
DISTNAME= cld3-3.0.13
PKGREVISION=	2
CATEGORIES= textproc
MASTER_SITES= ${MASTER_SITE_GITHUB:=google/}
GITHUB_TAG= ${PKGVERSION_NOREV}
DISTFILES= cld3-3.0.13.tar.gz
SITES.cld3-3.0.13.tar.gz= -https://github.com/google/cld3/archive/refs/tags/3.0.13.tar.gz
HOMEPAGE= https://github.com/google/cld3/
COMMENT= Compact language detector version 3
LICENSE= apache-2.0
USE_LANGUAGES= c c++
.include "../../devel/protobuf/host-protoc.mk"
CMAKE_CONFIGURE_ARGS+= -DPROTOBUF_PROTOC_EXECUTABLE=${PROTOC_FOR_BUILD:Q}
CMAKE_CONFIGURE_ARGS+= -DCMAKE_POLICY_VERSION_MINIMUM=3.5
CMAKE_CONFIGURE_ARGS+= -DBUILD_SHARED_LIBS=ON -DCLD3_BUILD_TESTS=OFF
INSTALLATION_DIRS+= share/licenses/cld3
post-install:
	${INSTALL_DATA} ${WRKSRC}/LICENSE ${DESTDIR}${PREFIX}/share/licenses/cld3/LICENSE
.include "../../devel/protobuf/buildlink3.mk"
.include "../../devel/cmake/build.mk"

.include "../../mk/bsd.pkg.mk"
